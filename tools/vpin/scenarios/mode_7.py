# mode_7 (torpedoes): three torpedo shots. Each plays sh_mode_7_shot_made: first the load
# close-up m7_load (torpedo slides into the tube, rammer, hatch slams, lamp; 1.6 s), then at
# 1.7 s the status picture mode_7_shot_made: the launcher from above, the earned torpedoes in
# their tubes and the new one flashing three times (0.6 s), then LOADED + the value on the
# same picture at 0.6 / 0.72 s. Expected: shot 1 shows torpedo 1 flashing; shot 2 shows 1 steady and 2 flashing; ...
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
since_start = pin.mark()
pin.trigger("start_mode_7")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_7", timeout=10)
# the mode start slide (sh_mode_7_start, priority 700) covers anything played under it, and it
# goes ~1 s after the show's mode_start_slide_end: shoot after it, or the first shot is hidden
pin.wait_event("slide_mode_7_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")
for n in (1, 2, 3):
    since = pin.mark()
    pin.tap("s_torpedo")
    pin.wait_event("slide_m7_load_created", timeout=5, since=since)
    pin.note(f"torpedo shot {n}: load close-up")
    pin.wait_event("slide_mode_7_shot_made_created", timeout=5, since=since)
    pin.note(f"torpedo shot {n}: m7shotmade = {pin.eval('current_player.m7shotmade')}")
    pin.wait(4)                            # the show is 3.7 s; 1.7 s of it already passed
# the 4th shot: the finale (m7_final v2, 5.76 s); COMPLETED must come after it (mode_finish_long, 6 s)
since = pin.mark()
pin.tap("s_torpedo")
pin.wait_event("slide_m7_final_created", timeout=5, since=since)
pin.note("torpedo shot 4: finale")
pin.wait_event("mode_completed", timeout=12, since=since)
pin.note("mode_completed (should be ~6 s after the 4th shot, after the finale)")
pin.wait(3)
