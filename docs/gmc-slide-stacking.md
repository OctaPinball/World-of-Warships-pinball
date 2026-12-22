# Slide stacking under GMC: findings and fixes

Moving from mpf-mc to GMC changed how slides cover each other. This file records what we found
(December 2026, branch `migrate-to-0.80`), why it happens, and how each problem was fixed, so the
fixes are not undone by accident and new cases can be handled the same way.

GMC source references are to `addons/mpf-gmc/classes/` (the installed addon, not edited by us).

Contents:

1. [GMC shows the whole slide stack](#1-gmc-shows-the-whole-slide-stack)
2. [z_index is global: z bands](#2-z_index-is-global-z-bands)
3. [Slide backgrounds](#3-slide-backgrounds)
4. [Stopped modes did not clear their slides](#4-stopped-modes-did-not-clear-their-slides)
5. [A widget remove without `slide:`](#5-a-widget-remove-without-slide)
6. [Flicker during slide hand-overs](#6-flicker-during-slide-hand-overs)
7. [Equal priorities have no fixed order](#7-equal-priorities-have-no-fixed-order)
8. [Known open cases](#8-known-open-cases)

---

## 1. GMC shows the whole slide stack

In `mpf_display.gd` every slide in the stack stays a child of the `_<display>_slides`
container, ordered by priority (`_update_stack` sorts and `move_child`s them). Lower slides are
never hidden. mpf-mc behaved differently: a slide's default `background_color` was opaque black
(`000000ff`), so only the top slide was ever visible.

Result after the migration: slides seemed to "stay" or "stack up". They were removed correctly
in most cases; what we saw was a lower slide showing through a top slide that had no
background, plus high-z widgets of a lower slide drawing over the top slide (section 2).

**Decision:** keep transparency possible (a slide may deliberately show what is below it), but
slides get the primary order and z only decides inside one slide.

## 2. z_index is global: z bands

Godot's `z_index` is global to the canvas, not per slide. A `z_index = 60` widget on a lower
slide draws over a `z_index = 0` label on a higher slide. Before the migration this was hidden
because `score_single` used z 0 everywhere and the slides above it used higher values.

**Fix: z bands.** Each slide owns 100 z values:

- `scripts/slide_z_bands.gd` (a node next to the display in `slides/dmd_window.tscn`) listens
  to `child_order_changed` on GMC's slide container and sets each slide root to
  `z_index = 100 × its index` with `z_as_relative = true`. The cap is 3900 (GMC's overlay slide
  is at 4000, Godot's limit is 4096); above it a warning is printed once. The addon is untouched.
- Every element inside a slide adds its own z on top (`z_as_relative`). The **effective** z of
  an element (its own plus its parents' up to the slide root) must be **0..99**. The design root
  keeps z 0. The generator (`_check_z_band` in `addons/mpf_design_tools/mpf_scene_generator.gd`)
  warns about a nonzero root z, `z_as_relative = false`, or an effective z outside 0..99.
- **Level rule per slide** (`tools/mpf_yaml_import/mpf_yaml/z_levels.py`): 0 = bottom /
  background; the other distinct values are spaced 10 apart around 50 (1 value → 50,
  3 → 40 50 60, 9 → 10..90); above 9 levels 5 apart (high_caliber has 11: 30..75); 100 is never
  used. Slides that share a widget are levelled together.
- `tools/mpf_yaml_import/normalize_z.py` applied the rule to all design scenes (815 lines in
  42 files). The yaml export uses the same rule.

## 3. Slide backgrounds

To get back mpf-mc's look, every slide migrated from yaml has a black full-screen `ColorRect`
named `background` as its **first child** (z 0, `mouse_filter = IGNORE`). Delete it where a slide
should be see-through.

- New slides: the importer (`_make_slide` in `addons/mpf_design_tools/mpf_yaml_importer.gd`) adds
  it.
- Existing slides: `tools/mpf_yaml_import/add_slide_backgrounds.py` added it to 53 slides.
  Hand-made design scenes (no `metadata/mpf_source` on the root) are not touched.

## 4. Stopped modes did not clear their slides

mpf-mc removed a mode's slides and widgets when the mode stopped. GMC does the same in
`MPFDisplay._on_clear`, **but** `_ready` connects `MPF.server.clear` only after
`if not self.initial_slide: return`. Our display has no `initial_slide`, so the signal was never
connected: e.g. the last capture phase (`capturing_slide_6`) stayed after the hurry-up ended.

**Fix:** `scripts/display_clear_hook.gd` (a node next to the display in
`slides/dmd_window.tscn`) connects `MPF.server.clear` to the display's `_on_clear` if it is not
connected yet. Keep it unless GMC fixes this.

## 5. A widget remove without `slide:`

`MPFDisplay.process_widget` calls `get_slide(settings.get("slide"))`; without `slide:` that is
`get_slide(null)` → the **current (top)** slide. A widget that sits on a lower slide is not found
and stays on screen.

**Fix:** every `widget_player` / show-step `remove` names the slide its `play` used.
`tools/mpf_yaml_import/fix_widget_removes.py` inserted 225 `slide:` lines in 11 files (it
re-verifies by reparsing with MPF's loader). **Run it again after adding new removes.** A remove
whose slide is not on screen only logs a GMC warning, it does no harm.

### A widget for a slide that is not on the display

`MPFDisplay.process_widget` drops a widget whose `slide:` is not in the stack ("Unable to add
widget ... target slide ... is not on this display"; GMC prints the same for a `remove`).
Fixed cases (2026-12-22): the mode icon/info widgets went to `mode_slide` on `start_mode_N`,
2.4 s before that slide exists (now `slide_mode_slide_active{mode.mode_N.active}`); mode 2's
`aa_fire_N` ran before `add_aa_slide` because of MPF's event queue (the event order in
`sw_bumper_hit` swapped); the status report widgets went to a slide nothing played (the
feature finished: config_support_status_report.yaml); capturing widget_2's late remove after
capturing_slide had expired (now its own `expire`).

## 6. Flicker during slide hand-overs

**Symptom:** a slide that should already be gone shows for an instant, e.g. `capturing_slide_6`
between `captured_slide` and `score_single`, or `hc_super_slide` between the two super jackpot
transition slides.

### How GMC processes slide commands

- One MPF event that triggers a `slide_player` (or `widget_player`) reaches GMC as **one BCP
  message**, and GMC handles it **within one frame**. Nothing can flash inside one message.
- Inside the message the yaml order is kept, but the two actions differ:
  - `remove` re-sorts the stack **immediately** (`MPFDisplay.action_remove` → `_update_stack`);
  - `play` only adds the slide; the stack is re-sorted **once, at the end of the message**
    (`MPFWindow._play_scene` → `display.update_stack`).
- Between **two** messages there is a BCP round trip of ~20–60 ms. During it the display shows
  whatever is on top at that moment.

### The two causes we found

1. **An `expire` racing an event.** `expire` is a GMC-side timer. If the slide that should
   replace the expiring one comes from MPF (a show step, a timer), GMC's timer usually wins and
   the slide below is visible until the BCP message arrives.
   Case: `super_transition_slide_1` (expire 2 s) and the show that plays `super_transition_slide_2`
   at +2 s → `hc_super_slide` flashed.
2. **A chain through MPF.** The top slide is removed → GMC posts `slide_X_removed` → MPF reacts
   (stops the mode, posts another event) → the `clear` or the next slide comes back over BCP.
   Meanwhile the slide below is on top.
   Case: `captured_slide` removed → `slide_captured_slide_removed` → capture hurry-up stops →
   `clear` removes `capturing_slide_6` ~55 ms later → `capturing_slide_6` flashed.

### The fix: one event, play first, then remove bottom-up

- Put "remove the old slide(s)" into **the same event** as "play the new one", so it is one BCP
  message and one frame.
- If the old slide has an `expire`, make it **longer** than the hand-over (a safety net only), so
  GMC's timer cannot beat the event.
- **Order inside the event:** list the `play` first, then the `remove`s, starting from the
  covered slides and ending with the visible one. If the visible slide were removed first, the
  slide below it would become the current slide for an instant: not visible (same frame), but
  GMC posts `slide_<below>_active`, which can start shows and widgets again.
- Removing a slide that is not on screen is harmless (GMC logs a warning).

Example 1, `config/support/config_support_hc.yaml`, the super jackpot instructions:
`activate_super_transition_slide_2` plays slide 2, then removes slide 1 (whose expire, 2.5 s,
is only a safety net); `activate_super_transition_slide_1` plays slide 1, then removes
high_caliber (that remove used to sit in `activate_jackpot_to_super`, one message earlier, and
made `hc_super_slide` active for 0 ms, starting the `gun_*_side` widgets early).

Example 2, `modes/capture_hurryup/config/capture_hurryup.yaml`: `remove_captured_slide` removes
`capturing_slide_6` (covered) first and `captured_slide` (visible) second, so the mode stop that
follows `slide_captured_slide_removed` has nothing left to uncover. `captured_slide` has
`priority: 20` and `capturing_slide_6` `priority: 10` so their order is fixed (section 7).

### Exception: a cross-fade (tried, not used)

Tried on the super jackpot instructions on 2026-12-22 and rejected: halfway through an opacity
cross-fade both pictures show at half brightness, so the whole DMD greys out. The user prefers
the hard cut, so no yaml uses `transition:` now. The tooling stays, in case a fade is wanted
somewhere; this is how it has to be wired:

GMC ignores mpf-mc's slide_player `transition:`. `import_mpf_animations.gd` turns
`transition: type: fade` into a `created` animation on the slide root (opacity 0 → 1). GMC does
try to keep the outgoing current slide until the incoming slide's animation ends
(`MPFDisplay._update_stack`: `await new_slide.animation_finished`), but at the end of every
BCP message it re-sorts the stack once more, and then the waiting slide is no longer the
current one, so it is deleted at once. A remove in the same event as the play therefore cuts
the fade to "out of black".

For a cross-fade, keep the old slide in the stack while the new one fades in, and remove it
later, once it is covered: the play alone in the event, the old slide's removal in a later
event (or its `expire`) after the fade time. Removing a covered, non-current slide changes
nothing on screen and makes no slide active, so it cannot flash. (Tried for HC → slide 1 →
slide 2: high_caliber removed with slide 2's play, slide 1 by its own 2.5 s expire.)

### Finding new cases

`tools/find_slide_flicker.py` scans an MPF log (standard-library python, any interpreter):

```
python tools/find_slide_flicker.py                       # newest logs/*-mpf-*.log
python tools/find_slide_flicker.py logs/<file>.log --max-ms 500
```

GMC posts `slide_<name>_active` / `_inactive` back to MPF, and MPF logs them. The script reports
every slide that was active for a short time:

- `FLASH` (5 ms .. `--max-ms`, default 300): visible on the DMD. Cause 1 or 2 above.
- `BLIP` (< 5 ms): inside one message, not visible, but `slide_<name>_active` was posted.
  Usually a `remove` listed before the `play`, or a removal arriving just before a play.
- `uncovered` means the slide became active because the one above it went away (no
  `'cmd': 'slides_play'` in the event args); `played` means it was just played and covered at
  once.

Then open the log at the printed line numbers and read the `Event: ======'…'======` lines
before them: which event removed the top slide, and which event brought the next one. Checked
against the logs of 2026-12-22: the run before the fix shows the three ~55 ms flashes
(`capturing_slide_6`, `hc_super_slide` twice), the runs after it do not.

Not every hit is a bug: a slide that is meant to show for a moment, or a `played` slide that a
higher one covers in the next message on purpose, is fine.
Examples from the log of 2026-12-22 17:08:

- `score_single` `uncovered` for 235 / 168 ms between two `capturing_slide`s: the first one
  expired (1 s) and the player hit the next capture shot a moment later. Game timing, not a bug.
- `capturing_slide` `played` for 52 ms, then `capturing_slide_6`: a real bug. The last capture
  hit played an empty `capturing_slide` (no show for count 0) in the same MPF handler that
  starts capture_hurryup. Fixed by `advance_capturing{count > 0}` in
  `modes/capture/config/capture.yaml`: a slide that a mode change replaces at once should not
  be played at all.
- `score_single` `BLIP` 0 ms when the HC super ends: see section 8 (accepted).

## 7. Equal priorities have no fixed order

`_update_stack` sorts with `sort_custom` (`a.priority < b.priority`), which is **not stable**: two
slides with the same priority (mode priority + slide_player `priority`) can swap places on any
re-sort. If two slides of the same mode can be on screen together, give them different
`priority` values in the `slide_player`.

## 8. Known open cases

Checked in a running game with `tools/vpin` (2026-12-22; scenarios in `tools/vpin/scenarios/`):

- **Fixed:** commander skill (`slide_t_<n>_<m>_slide_removed` -> `exit_commader_skill`, a 23 ms
  `commander_skill_slide` FLASH): the award slide now comes from the show `sh_commander_award`,
  which removes it and `commander_skill_slide` in one step. Container "more time"
  (`slide_container_time_removed` played the text, a 26 ms `score_single` FLASH): the show
  `sh_container_time` hands over in one step.
- **No flash seen:** the main hole queue (port_hole_manager phases, container award text and
  `container_slide_end`, `scenarios/port_hole.py`).
- **Fixed (game bug):** the battle start waited for `slide_hc_start_end_removed`, but its show
  (then `sh_start_hc_multiball`, on `battle_will_start`) had been an empty `#TODO` since the
  2025 rework, so the battle never started and the citadel magnet kept the ball. Now
  `sh_battle_start` plays a placeholder text slide `battle_start` (2 s; the final battle intro
  is still to be made, the 2021 show used the old HC intro) and its show_player posts
  `battle_start_show_finished` when it completes (`events_when_completed`, not `_stopped`: a
  ball end during the show must not start the battle), which starts the battle
  (`scenarios/battle.py`, 2026-12-23).
- **Open risk (game design):** when all ten mode achievements are completed, phase 2 of the
  main hole queue posts `start_mode`, which starts nothing, and `select_consumable_wizard`
  (mode_lit's `events_when_all_completed`) has no handler, so the phase would wait for
  `mode_start_slide_end` forever. Could not be reached with vpin (a real mode end is needed);
  from the MPF achievement code.
- **Fixed (game bug):** phase 1 of the main hole queue waited for
  `slide_mode_4_shot_made_slide_2_removed`, but `sh_mode_4_shot_made` had been an empty `#TODO`
  since the 2025 rework, so with mode_4 running the ball stayed in the main hole. The show now
  plays a temporary text slide (`design/mode_4_shot_made.tscn`) and its show_player posts
  `mode_4_shot_made_end` when it stops (`events_when_stopped`: at its end or when mode_4 stops),
  which ends the phase (`scenarios/port_hole_mode_4.py`).

- **`score_single` BLIP when the HC super ends** (accepted): stopping hc_multiball_super
  `clear`s `hc_super_slide` one message before hc_multiball's `mode_hc_multiball_started` plays
  `high_caliber`, so `score_single` is active for 0 ms. Not visible, and nothing listens to
  `slide_score_single_active`, so it is left as is; fixing it would mean playing `high_caliber`
  before the super mode stops. Revisit if something starts listening to that event.
- **`mode_slide` FLASH (~27 ms) at a mode end** (log 2026-12-22 18:06, lines 2134–2137;
  accepted, game timing): mode 2's AA-fire timer ended (`timer_aa_fire_expire_timer_complete`
  removes `mode_2_shot_made_slide`, mode_2.yaml) 21 ms before the mode timer ended
  (`mode_completed` → `mode_end_completed_slide`). Two independent timers; it only happens when a
  shot made slide expires in the mode's last moment. Like the capture example in section 6.
- `slide_container_ball_text_removed` has two unordered handlers (container and
  port_hole_manager); MPF warns that their order is random.
