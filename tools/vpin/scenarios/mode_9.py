# mode_9 (main battery shells): three drop target shots. Each plays sh_mode_9_shot_made: first
# the load close-up m9_load (the shell is rammed, the powder bags are rammed in behind it, the
# sliding block slams up and locks, lamp; 2.56 s), then at 2.6 s the status picture mode_9_shot_made: the
# turret from above, the loaded shells in their chambers and the new one flashing three times
# (0.6 s), then LOADED + the value on the same picture at 0.6 / 0.72 s. Expected: shot 1 shows shell 1 flashing; shot 2
# shows 1 steady and 2 flashing; shot 3 shows 1 and 2 steady and 3 flashing. The 4th, citadel
# shot (s_citadel) plays the finale m9_final (2027-01-01, 5.92 s); COMPLETED must come after it
# (mode_finish_long, 6 s).
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
since_start = pin.mark()
pin.trigger("start_mode_9")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_9", timeout=10)
# the mode start slide covers anything played under it: shoot after it is gone
pin.wait_event("slide_mode_9_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")
for n in (1, 2, 3):
    since = pin.mark()
    pin.tap("s_drop_target")
    pin.wait_event("slide_m9_load_created", timeout=5, since=since)
    pin.note(f"shell shot {n}: load close-up")
    pin.wait_event("slide_mode_9_shot_made_created", timeout=5, since=since)
    pin.note(f"shell shot {n}: m9shotmade = {pin.eval('current_player.m9shotmade')}")
    pin.wait(3)                            # the show is 4.6 s; 2.6 s of it already passed
pin.wait(1)
# the 4th, citadel shot: the finale (m9_final, 5.92 s); COMPLETED ~6 s after it
since = pin.mark()
pin.tap("s_citadel")
pin.wait_event("slide_m9_final_created", timeout=5, since=since)
pin.note("citadel shot: finale")
pin.wait_event("mode_completed", timeout=12, since=since)
pin.note("mode_completed (should be ~6 s after the citadel shot, after the finale)")
pin.wait(3)
