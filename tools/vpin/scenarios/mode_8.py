# mode_8 (SURV. RADAR): four ramp shots. Shots 1-3 play sh_mode_8_shot_made: m8_load (antenna
# close-up 0.72 s, then the radar scope: the sweep lights the new contact, the readout shows
# BRG + RNG, the blinking value and N of 4 contact boxes filled; 3.0 s). Shot 4 plays sh_mode_8_spotted: m8_ready (scope lock, the radar line
# reveals the enemy ship, red outline + eye, ENEMY SPOTTED + value on that picture from 3.9 s;
# 5.1 s), then the
# COMPLETED show must start 5.1 s after the shot (the show restarts the mode_finish timer at
# 1.5 s and 3.1 s), not at 2 s. Expected: shot n lights contact n; no flash between m8_ready
# and the COMPLETED slide.
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
since_start = pin.mark()
pin.trigger("start_mode_8")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_8", timeout=10)
# shoot after the mode start slide (priority 700), or the first shot is hidden under it
pin.wait_event("slide_mode_8_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")
ramps = ["s_left_ramp_made", "s_right_ramp_made", "s_left_ramp_made", "s_right_ramp_made"]
for n in (1, 2, 3):
    since = pin.mark()
    pin.tap(ramps[n - 1])
    pin.wait_event("slide_m8_load_created", timeout=5, since=since)
    pin.note(f"ramp shot {n}: m8_load, m8shotmade = {pin.eval('current_player.m8shotmade')}")
    pin.wait(3.6)                          # the show is 3.0 s
since = pin.mark()
pin.tap(ramps[3])
pin.wait_event("slide_m8_ready_created", timeout=5, since=since)
t_ready = time.time()
pin.note(f"ramp shot 4: m8_ready, m8shotmade = {pin.eval('current_player.m8shotmade')}")
pin.wait_event("mode_8_completed", timeout=8, since=since)
pin.note(f"mode_8_completed {time.time() - t_ready:.2f} s after m8_ready (expected ~5.1)")
pin.wait_mode("mode_8", active=False, timeout=5)
pin.wait(4)
