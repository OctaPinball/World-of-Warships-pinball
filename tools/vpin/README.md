# vpin — scripted play on the virtual machine

Drives the game the way the MPF Monitor does: a BCP client on MPF's port 5051 that sets
switches, posts events and follows events, modes, player variables and switch changes. The GMC
window saves every changed DMD picture (`scripts/dmd_capture.gd`), so a run can be checked
afterwards against the MPF log.

Run everything with the MPF venv python, from the project folder:

```powershell
$py = "E:\MPF\wows\venv\mpf\Scripts\python.exe"
& $py tools\vpin\vpin.py launch --name hc_test      # GMC window + MPF, frame capture on
& $py tools\vpin\vpin.py state                      # running modes, player variables
& $py tools\vpin\vpin.py tap s_start                # press + release switches
& $py tools\vpin\vpin.py sw s_lock_1 1              # set a switch (1 / 0 / -1 toggle)
& $py tools\vpin\vpin.py trigger jackpot_start      # post an MPF event
& $py tools\vpin\vpin.py eval current_player.score "mode.hc_multiball.active"
& $py tools\vpin\vpin.py run tools\vpin\scenarios\smoke.py
& $py tools\vpin\vpin.py sheet --from 21:50:24 --to 21:50:33   # contact sheet of frames
& $py tools\vpin\vpin.py at 22:02:26,320 22:02:27,000  # frames ON SCREEN at these times
& $py tools\vpin\vpin.py report                     # Godot/GMC warnings, MPF errors, flashes
& $py tools\vpin\vpin.py stop                       # stop what launch started
```

`sh tools/vpin/run_all.sh [names]` (Git Bash) runs scenarios each in a fresh game:
launch → run → report → stop; output under `tools/vpin/out/`.

## Checking a change (the usual workflow)

1. **Is a game already running?** `netstat -ano -p TCP | grep -E ":505[01] .*LISTENING"`. If it
   is the user's own (e.g. `mpf.exe both`, check the process with `Get-CimInstance
   Win32_Process`), ask them to close it; never stop a process vpin did not start (`stop` only
   kills the pids in `out/pids.json`).
2. **Write or pick a scenario** in `scenarios/`. Reach the state the way the game does: real
   switches where it is cheap, otherwise the events the game itself posts (read the yaml for
   them; e.g. mode_lit posts `start_mode_N` + `mode_will_enabled`, the HC super comes from the
   state machine event `jackpots_lit_complete`). An event posted outside its context can give
   misleading results (`more_time` outside a mode: widget warnings; `mode_N_completed` does not
   complete an achievement that was not started).
3. **Run it** in a fresh game: `sh tools/vpin/run_all.sh <name>` (launch, run, report, stop).
   The report lists Godot/GMC warnings, MPF errors and slide flashes (`find_slide_flicker.py`).
4. **Look at the frames**: the scenario output and `vpin_log.txt` give the wall times of the
   actions; `vpin.py at --run <run dir> <times...>` builds a sheet of what was on screen at those
   times (open the PNG with Read). `frames.csv` lists every change, so a one-frame blink shows up
   as two rows a frame apart (the status report black blink was found that way).
5. **Check the MPF log** of the run (`<run dir>/mpf_log.txt` names it) when a wait times out:
   the events after the last good one usually show what the game waited for (empty `#TODO`
   shows were the cause twice: mode_4 shot made, battle start).
6. Add the scenario to `run_all.sh`'s default list and the table below.

## Scenarios (`tools/vpin/scenarios/`)

| Scenario | Checks | Reaching the state |
| --- | --- | --- |
| `smoke` | game start, launch, drain | — |
| `status_report` | flipper cradle pages | hold `s_left_flipper` 3 s |
| `mode_7` | load close-up (`m7_load`) → torpedoes + LOADED and the value | `start_mode_7` + `mode_will_enabled` (what mode_lit posts), `s_torpedo`; shoot after the mode start show |
| `mode_9` | shell load close-up (`m9_load`) → turret + LOADED and the value on drop target shots 1–3; the citadel finale (`m9_final`) on the 4th, COMPLETED 6.0 s after it | `start_mode_9` + `mode_will_enabled`, `s_drop_target`, then `s_citadel`; shoot after the mode start show |
| `mode_8` | radar load (`m8_load`) on ramp shots 1–3, ENEMY SPOTTED (`m8_ready`) on the 4th, COMPLETED 5.1 s after it | `start_mode_8` + `mode_will_enabled`, `s_left_ramp_made` / `s_right_ramp_made` |
| `mode_6` | sonar load (`m6_load`) on damage target shots 1–3, underwater reveal (`m6_ready`) on the 4th, COMPLETED 3.5 s after it | `start_mode_6` + `mode_will_enabled`, `s_ricochet_1..4` |
| `mode_4` | main hole shots: smoke canister load (`m4_load`) on shots 1–3, ball out ~3.0 s after each; SMOKE READY (`m4_ready`) on the 4th, COMPLETED 3.5 s after it, then the ball | `start_mode_4` + `mode_will_enabled`, `s_main_hole` |
| `mode_5` | engine telegraph load (`m5_load`) on orbit shots 1–3, FLANK SPEED (`m5_ready`) on the 4th, COMPLETED 3.5 s after it | `start_mode_5` + `mode_will_enabled`, `s_left_loop_made` / `s_right_loop_pre` → `s_right_loop_made` |
| `mode_1` | damage control charge (`m1_charge`: impact, leak / fire / turret repair, 4-compartment silhouette) on hits 1–3, the 8 s finale (`m1_final`) on the 4th, COMPLETED 8.0 s after it | `start_mode_1` + `mode_will_enabled`, `s_dmg_1` … `s_dmg_4` |
| `mode_3` | the FIGHTER film: `m3_takeoff`, `m3_chase`, `m3_sight` on pen target shots 1–3, `m3_kill` (SKY CLEAR) on the 4th, COMPLETED 3.5 s after it | `start_mode_3` + `mode_will_enabled`, `s_pen_1..3` |
| `mode_2` | DEF. AA shot made: one bomber per bumper hit in `m2_air_defense` (Godot output: one `[m2_air_defense] shot N` line per plane), single hits, the 2 s gap and the slide coming back with the same wave, a burst of 4, the global award (4 at once), the 20th: `m2_final` 1.2 s later, COMPLETED 4.0 s after it | `start_mode_2` + `mode_will_enabled`, `s_bumper_1..3`, `mglobalcalculate` |
| `mode_2_aa` | bumper hits during mode_2, no "Unable to add widget" (the aa_fire widgets it was written for were replaced by `m2_air_defense` on 2026-12-28; `mode_2` is the full check) | `start_mode_2`, bumpers |
| `aircraft_carrier` | slide + plane animations | `s_side_ramp_pre` |
| `dmg_con` | mode 10 countdown bar | `start_mode_10` |
| `hc` | locks → multiball → super → multiball ends in the super | ramps light the lock, `s_lock_N`; super = `jackpots_lit_complete` (the state machine event; `super_jackpot_start` alone skips `sh_jackpot_to_super`); a ball into the super hold (`s_lock_1`) |
| `commander` | commander skill award → mode stop, no flash | `increase_commander_skill`, `start_commander_skill`, `select_commander_skill` (config_keys events) |
| `container_more_time` | container "more time" picture → text, no flash | `more_time` (outside a mode: `frozen_widget` warnings are expected) |
| `port_hole` | main hole queue: mode start + container award | `container_lanes_lit_complete`, `s_main_hole`; without mode_4 |
| `port_hole_mode_4` | main hole during mode_4: shot made show (`m4_load`), the queue ends, the ball comes out (twice) | `start_mode_4` + `mode_will_enabled`, `s_main_hole` |
| `bomb` | bomb award: cargo steps queued in order, nothing after the landing, TOTAL BOMBS counts the bomb at the landing | `s_pen_1..3`: three single hits, a burst of three, one hit + a burst of three |
| `capture` | capture letters, widget expire, no widget warnings | `s_left_ramp_made` / `s_right_ramp_made` |
| `battle` | battle start (placeholder battle_start slide), ship HP bar | 5× `s_drop_target`, `s_citadel`, then `s_pen_N` |
| `hc_fx` | HC fire (5 FPS) and hull glow (4 FPS) animations | HC multiball as `hc`, then `jackpot_1_unlit_hit`, `spot_double_jackpot_1` |
| `hc_no_hold` | the same with no ball held: the super ends with `award_no_super_jackpot` and the HC must still end | as `hc`, without the hold |

- Only one game can run (GMC port 5050, MPF port 5051): `launch` refuses if either is in use.
  An open MPF Monitor is fine, it connects to this MPF too.
- **Never probe port 5050 by connecting to it**: GMC takes the first connection as MPF and
  shuts down when it closes. `launch` reads the ports from `netstat`.
- The platform is `smart_virtual` (config_hardware.yaml): ball devices move balls by
  themselves (trough → plunger, ejects). A drain is one more trough switch going active
  (`pin.drain()`); a ball entering a device is its ball switch going active.
- The switch map has test shortcuts (e.g. `s_right_inlane` started the mode wizard in the
  first smoke run). Read the mode yaml before choosing switches for a scenario.

## Output (`tools/vpin/out/<run>/`, gitignored)

| File | What |
| --- | --- |
| `frames/*.png`, `frames/frames.csv` | every changed DMD picture; csv: file, wall time (MPF log format), ms |
| `vpin_log.txt` | what the scenarios / commands did, with wall times |
| `godot_stdout.txt`, `mpf_stdout.txt` | process output; the MPF log is in `logs/` as usual |

Match a picture with the log by its wall time. `tools/find_slide_flicker.py` on the run's MPF
log finds hand-over flashes as before.

## Scenario API (`pin`, a `vpin.Pin`)

A scenario is a Python file run by `vpin.py run`; it gets `pin`:

| Call | Does |
| --- | --- |
| `pin.tap(name, hold=0.1, after=0.2)` | press and release a switch |
| `pin.sw(name, state)` | set a switch |
| `pin.trigger(event, **kwargs)` | post an MPF event |
| `pin.start_game()` / `pin.plunge()` / `pin.drain()` | start + wait for ball_started / launch / drain a ball |
| `pin.mark()` | event index; pass as `since=` so a wait sees only later events |
| `pin.wait_event(name, timeout, since, where)` | wait for an event, returns its kwargs |
| `pin.wait_mode(name, active=True, timeout)` | wait for a mode to start / stop |
| `pin.eval(placeholder)` | evaluate an MPF placeholder (`device.switches.s_trough1.state`, ...) |
| `pin.events`, `pin.modes`, `pin.player_vars` | what MPF reported so far |
| `pin.note(text)` | timestamped line in the output and `vpin_log.txt` |
