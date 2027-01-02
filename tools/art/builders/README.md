# Shot made builders (2026-12-23 … 2027-01-01)

The Python / Lua / shell scripts the Claude sessions used to build the shot made animations of
mode_1 … mode_9. They lived in the sessions' shared notes folder and were copied here on
2027-01-02 so they are not lost. Lessons from the same work: `docs/dmd-animation-lessons.md`.

They are **working tools, not polished ones**: absolute paths to this machine
(`E:/MPF/wows/...`, the MPF venv, `C:/Program Files/Aseprite`), each written for one mode, and
some are drafts of earlier versions (`*_v1_day*`, `mock_b*`). Run them with the MPF venv python
(Pillow is in it) from any folder; most take the repo path as their first argument (read the
header comment of each).

## Three kinds of script

| Kind | Writes | Examples |
| --- | --- | --- |
| **draw** | placeholder art as PNG layers under `<folder>/layers/` (gitignored) | `m1/m1_draw.py`, `m2/m2_draw.py`, `m7_m9/fx_v2.py`, `m7_m9/m9art.py` |
| **build_ase** | those layers → `art/<file>.aseprite` (Aseprite batch + `ase_build.lua`) | `m1/build_ase.sh` |
| **build** | the design scenes `design/m<N>_*.tscn`: Sprite2D layers at 0,0, one AnimationPlayer with one discrete key per change at 25 FPS | `m1/build_m1.py`, `m8/build_m8.py`, `m7_m9/build_m7_final_v2.py` |

Then `tools/art/export_art.py` exports the `.aseprite` files to `images/`, the user's Godot editor
imports them (never `Godot --import`), and the generator + vpin check the result.

**Careful:**
- A **draw + build_ase** run **overwrites `art/*.aseprite`**. If the user has redrawn a file in
  Aseprite since, that work is lost. Check `git log art/<file>.aseprite` first.
- A **build** run overwrites its design scenes. A scene that was hand-edited afterwards (e.g. the
  mode_8 value moved down 3 px) must have the same change in its builder, or the next run writes
  the old value back.

## Reusable for a new job

| Script | Does |
| --- | --- |
| `m1/preview_tscn.py` | Renders a hand-made design scene to a GIF without Godot. `PANEL=1` simulates the PIN2DMD (MPF's gamma table), `DT` sets the time step. |
| `m1/weak_edges.py` | Marks neighbouring pixels whose panel levels are too close (under 3×). |
| `m7_m9/tscn_render.py` | Renders a simple scene to a preview GIF + contact sheet. |
| `m5/vpin_gif.py`, `m8/mkgif.py` | A GIF of what was on screen in a vpin run between two wall times. |
| `storyboard/make_m*_storyboard.py` | Sketch frames at 25 FPS for the storyboard artifact. |

## Folders

`m1` … `m8`: one mode each (`m7_m9`: mode_7 and mode_9, the load close-ups, status pictures and
both finales). `storyboard`: storyboard sketch makers.
