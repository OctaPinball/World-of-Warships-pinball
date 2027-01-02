# mode_4 (SMOKE GENERATOR): four main hole shots. The ball waits in the main hole while the shot
# made show runs; the show's stop posts mode_4_shot_made_end, which ends phase 1 of the main hole
# queue and lets the ball out (port_hole_manager.yaml). Shots 1-3 play sh_mode_4_shot_made:
# m4_load (smoke generator close-up, then the canister rack, SMOKE n/4 + value; 3.0 s), so the
# ball comes out ~3.0 s after the shot. Shot 4 plays sh_mode_4_ready: m4_ready (destroyer lays
# smoke, TARGET LOST -> SMOKE READY; 3.5 s); the show restarts the mode_finish timer at 1.5 s,
# so mode_4_completed comes ~3.5 s after the shot, not at 2 s. The ball stays in the hole through
# the whole COMPLETED show (sh_mode_4_completed, ~9 s), which posts mode_4_shot_made_end 0.3 s
# before its end; only then does phase 2 start the next lit mode (its start slide must come after
# COMPLETED, with no score flash in between), and the ball comes out.
# Expected: shot n fills canister n; no flash between m4_ready and the COMPLETED slide.
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
since_start = pin.mark()
pin.trigger("start_mode_4")
pin.trigger("mode_will_enabled")               # what mode_lit posts with the start event
pin.wait_mode("mode_4", timeout=10)
pin.wait_event("slide_mode_4_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                         # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")
for n in (1, 2, 3):
    since = pin.mark()
    pin.sw("s_main_hole", 1)                   # the ball drops into the main hole
    pin.wait_event("slide_m4_load_created", timeout=8, since=since)
    t0 = time.time()
    pin.note(f"main hole shot {n}: m4_load, m4shotmade = {pin.eval('current_player.m4shotmade')}")
    pin.wait_event("mode_4_shot_made_end", timeout=8, since=since)
    pin.note(f"shot {n}: mode_4_shot_made_end {time.time() - t0:.2f} s after m4_load (expected ~3.0)")
    pin.wait_event("balldevice_bd_main_hole_ball_eject_success", timeout=10, since=since)
    pin.note(f"shot {n}: ball ejected {time.time() - t0:.2f} s after m4_load")
    pin.wait(2)
    pin.tap("s_bumper_2")
since = pin.mark()
pin.sw("s_main_hole", 1)
pin.wait_event("slide_m4_ready_created", timeout=8, since=since)
t_ready = time.time()
pin.note(f"main hole shot 4: m4_ready, m4shotmade = {pin.eval('current_player.m4shotmade')}")
pin.wait_event("mode_4_completed", timeout=8, since=since)
t_done = time.time()
pin.note(f"mode_4_completed {t_done - t_ready:.2f} s after m4_ready (expected ~3.5)")
pin.wait_mode("mode_4", active=False, timeout=5)
pin.wait_event("mode_4_shot_made_end", timeout=15, since=since)
pin.note(f"mode_4_shot_made_end {time.time() - t_ready:.2f} s after m4_ready (expected ~12.15)")
pin.wait_event("mode_completed_finished", timeout=5, since=since)
pin.note(f"COMPLETED show over {time.time() - t_done:.2f} s after mode_4_completed (expected ~9)")
pin.wait_event("balldevice_bd_main_hole_ball_eject_success", timeout=25, since=since)
pin.note(f"ball ejected {time.time() - t_ready:.2f} s after m4_ready")
pin.wait(4)
