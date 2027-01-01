# DMD animation lessons (shot made rework, 2026-12-23 … 2027-01-01)

What the shot made rework of mode_1 … mode_9 taught, for the next animation job (e.g. the High
Caliber multiball). The colour rules themselves are in `CLAUDE.md` ("The display", "Hand-drawn
art") and `art/README.md` ("Színek a valódi panelen"); this file does not repeat them.

## 1. The process that worked

1. **Ideas first, a few per mode**, then the user picks one. Don't build more than was picked.
2. **Storyboard before building**: the shared storyboard artifact
   (https://claude.ai/artifact/LLaferDYhsXJJW69VDisqu), one section per scene. Animated sketch
   GIFs at the real frame rate and real 128 × 32 size, plus timing, colours, and what is
   hand-drawn (Aseprite) versus built in Godot. The user agrees changes on previews there.
3. **Build**: art in `art/*.aseprite` (panel palette), scenes in `design/`, show + player wiring in
   yaml, a vpin scenario in `tools/vpin/scenarios/`.
4. **Check in the game**: generator (0 errors), `tools/check_player_names.py` (0 unknown),
   `sh tools/vpin/run_all.sh <mode>` (no GMC warnings, no MPF errors, no flashes), then look at
   the frames with `vpin.py at`.
5. **The user looks at it on the real panel**: `tools/vpin/showcase.py [modes…]` plays the modes
   one by one (Enter = next, r = again). Screenshots are not enough: every round of panel feedback
   changed colours or pace.
6. Iterate. Expect 2–5 rounds per scene.

## 2. What the user wanted, again and again

**Pace: slower than it first seems.** Every first version was judged too fast.
- The loads ended at 1.6 s (torpedo) and 2.56 s (shell); the mode_1 charge at 4.55 s; the finales
  at 5.8–8 s.
- A mechanical action needs its beats: a pause with the breech open, the block slamming, then a
  separate click when it locks and the lamp comes on.
- An impact needs ~1.3 s with a big blast, not a flash.
- Build a scene from one time-step constant (e.g. `DT = 0.05` in the mode_1 builder), so "everything
  1.25× slower" is one number.

**Text**
- **No separate slide just to show the score.** The caption and the value go onto the last picture
  of the scene (mode_4/5/7/8/9 status pictures, the finales). Make room with a shorter variant of
  the art (the 55 px `m7_launcher_short` / `m9_turret_short` layers).
- **No black boxes behind text**: the user dislikes them. A 1 px black outline on the text
  (`ls_outline` in the scenes) keeps it readable over art.
- Over a busy picture, dim the scene over ~6 frames to ~50 % before the text comes in (`dim`
  ColorRect in `m7_final` / `m9_final`).
- Check the width before promising a caption: at `font_10_b`, TORPEDO LOADED (94 px) did not fit
  beside the art, so only LOADED stayed. Keep text at least 3 px apart (the mode_8 value was moved
  down for this).
- Drop filler text (the FIRE! title, "n/3" fractions, READY lamps): the user removed each one.

**Effects**
- Big and wide. Thin water columns read as lines; 26 px wide columns with spray, foam rings and
  one combined big explosion read as an event.
- Physics-plausible: debris splashes where it hits the water; a breaking ship lifts 2 px and
  settles, it does not jump out of the water.
- Continuity across cuts: a torpedo wake must not vanish at a cut; the column starts as the wake
  arrives and its foam hides the wake's head.
- Night scenes only. Bright day skies could not be made readable on the panel (mode_2 went night
  only).

**Colour on the panel, beyond the palette rules**
- In a full scene, touching tones need ~4× panel level, not 2×: ships read best as light
  silhouettes on black, with white top edges, dark gaps and a bright waterline.
- But not one flat white area either: shade large shapes (light top/left, dark right, windows).
- Don't dither two far-apart tones: it reads as noise. Use solid bands.
- Smoke and backgrounds behind a light object stay in the two darkest greys.

## 3. Wiring in MPF / GMC

- **Pattern**: shots 1–3 play a "charge" show, the 4th a finale. Choose the show on the player
  variable event, e.g. `player_m1shotmade{value > 0 and value < 4}` /
  `player_m1shotmade{value == 4}`: a condition on the calculating event itself still sees the old
  count.
- **COMPLETED after a long finale**: the last shot restarts `mode_finish` (2 s), which would cut
  into the finale. Give the mode a longer timer (`mode_finish_long` 6 s for mode_7 / mode_9,
  `mode_finish_m1` 8 s for mode_1; `mode_timer.yaml` + `mode_manager.yaml`), and let the finale
  show run ~0.2 s longer than the timer so COMPLETED starts under it with no gap. A short scene
  can instead restart `mode_finish` from its show near the end (mode_2).
- **Measured timings run ~0.3 s short** when counted from the slide's `*_created` event (e.g.
  COMPLETED 3.23 s for a 3.5 s target): expected, not a bug.
- The very first scene of a game starts ~0.12 s late (Godot's first load of its textures), so its
  first frames can be skipped. Cosmetic; not fixed.
- Hand-editing a scene that a builder script wrote: change the builder too, or its next run writes
  the old value back.

## 4. Tooling and pitfalls

- **Never** `Godot --headless --import`: it breaks the LFS pointer images' tracked `.import`
  files. New images are imported by the user's open editor when its window gets focus; check with
  the `source_md5` in `.godot/imported/<file>-*.md5` against the image's md5.
- **Several sessions in one checkout**: the generator deletes and rewrites `_generated/` on every
  run, and vpin can run one game at a time. So sessions build in parallel but stop before the
  generator + vpin, and one session runs those for everybody, one mode after the other.
- **Builder scripts** (Python that writes `design/*.tscn` with discrete AnimationPlayer keys at
  25 FPS, and draws or exports the art) were kept in the sessions' shared notes folder, outside
  the repo: `side-session-notes/local_f4d8e02e-…/art_tools*/`. Useful ones for a new job:
  `art_tools_m1/preview_tscn.py` (renders a scene to a GIF without Godot; `PANEL=1` simulates the
  panel's gamma), `art_tools_m1/weak_edges.py` (marks neighbouring tones too close on the panel),
  `art_tools/tscn_render.py`.
- `vpin.py trigger` events never reach GMC (MPF does not echo events that came in over BCP), so
  GMC-side test tools listen to keys (the calibration tool: F5–F9).
