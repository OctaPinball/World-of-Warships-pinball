---
name: slide-flicker
description: Diagnose and fix a slide that flashes, flickers, reappears for an instant, or comes back after it should be gone on the DMD (GMC display), and slides that stay on screen or stack wrongly. Use when the user reports "felvillan", "villog", "villódzik", "megmarad a slide", "nem tűnik el", "nem jelenik meg", a GMC "Unknown widget name" error, or a slide hand-over looks wrong.
---

# Slide flicker: diagnose and fix

Background (read it if anything below is unclear): `docs/gmc-slide-stacking.md`, section 6 for
flicker, sections 1–5 and 7 for slides that stay, show through, or stack wrongly.

## 1. Get the facts from the log

1. Run the detector on the run where the user saw it (newest MPF log by default):

   ```
   E:\MPF\wows\venv\mpf\Scripts\python.exe tools/find_slide_flicker.py [logs/<file>.log] [--max-ms 500]
   ```

2. Pick the hits that match the slide the user named. `FLASH` = visible on the DMD;
   `BLIP` = not visible, but `slide_<name>_active` was posted (can restart shows/widgets).
   `uncovered` = the slide above it went away; `played` = played and covered at once.
3. Open the log at the printed line numbers and read the `Event: ======'…'======` lines before
   and after: which MPF event removed or expired the top slide, and which event brought the next
   slide. Note the timestamps: a gap of ~20–60 ms between them means two BCP messages.
4. Find those events in the yaml (`grep -rn "<event>" --include=*.yaml modes config shows`),
   and the shows that post them (`shows/*.yaml`).

If the detector finds nothing, the problem is probably not a hand-over: check z bands (section
2 of the doc), a missing `background` (section 3), a slide-less widget remove (section 5),
equal priorities (section 7), or a mode whose `clear` never came (section 4).

A widget or slide that never appears, or a widget that never goes away, may simply have a name
GMC does not know. Check both:

- the Godot log, `%APPDATA%\Godot\app_userdata\wows-godot\logs\godot.log` (older runs:
  `godot<date>.log` next to it), for `Unknown widget name` / `Unknown slide` and GMC warnings
  such as "Unable to add widget ... target slide ... is not on this display";
- `E:\MPF\wows\venv\mpf\Scripts\python.exe tools/check_player_names.py`: every slide / widget
  a yaml player or show asks for that has no scene (run the generator first). A name the
  yaml removes but that is a plain node on the slide instead of an `MPFWidget` shows up here.

## 2. Classify

- **Expire race:** the old slide has `expire:` and the new slide comes from MPF (show step,
  timer, event chain). GMC's timer wins, the slide below shows until the BCP message arrives.
- **Chain through MPF:** the old slide's removal (`slide_X_removed`, `widget_X_removed`) makes MPF
  stop a mode or post the next event; the slide below shows until `clear` / the next play
  arrives.
- **Wrong order inside one event** (`BLIP`): a `remove` of the visible slide is listed before the
  `play`, or a removal arrives in a separate message just before a play.

## 3. Fix: one event, play first, then remove bottom-up

- Put the removal of the old slide(s) into **the same `slide_player` event** as the play of the
  new one. One event = one BCP message = one frame, nothing can flash.
- Order inside that event: the `play` first; then the `remove`s from the covered slides up to the
  visible one. (`remove` re-sorts the stack at once, `play` only at the end of the message.)
- If the old slide has an `expire`, lengthen it past the hand-over so it is only a safety net.
- For a chain through MPF: remove the slides the stopping mode would `clear` in the same event,
  *before* the removal that triggers the chain (example: `remove_captured_slide` in
  `modes/capture_hurryup/config/capture_hurryup.yaml`).
- If two slides of the same mode can be on screen together, give them different `priority`
  values (GMC's sort is not stable).
- A remove of a slide that is not on screen is harmless (GMC warning only). Every widget remove
  needs `slide:` (`tools/mpf_yaml_import/fix_widget_removes.py`).
- Add a short yaml comment saying why the removes sit in that event (see the two examples in
  `config/support/config_support_hc.yaml` and `capture_hurryup.yaml`).

Do not change the GMC addon (`addons/mpf-gmc/`) to fix this.

## 4. Verify and record

- Replay the case yourself with `tools/vpin` (README there: a scenario, `run_all.sh`, then the
  report and the DMD frames); otherwise ask the user to replay it. Rerun the detector on the new
  log: the hit should be gone. A headless Godot test of the display is possible (how to run GMC headless:
  `tools/mpf_yaml_import/godot_cli/README.md`), but the log check is the cheapest proof.
- If the fix added or renamed a slide / widget name, `tools/check_player_names.py` must report
  `0 unknown name(s)`.
- Update section 8 ("Known open cases") of `docs/gmc-slide-stacking.md`: remove the fixed case,
  add new ones you found but did not fix.
