# mode_3 (FIGHTER): four pen target shots (s_pen_1..3, tag pen_target -> sw_pen_target) play the four parts of one short film:
# sh_mode_3_shot_made_1 m3_takeoff (catapult, takeoff, FIGHTER UP; 3.0 s), _2 m3_chase (pilot,
# goggles, dive, ATTACK DIVE; 3.0 s), _3 m3_sight (ring sight, thumb on the safety cover, IN MY
# SIGHTS; 3.0 s), _4 m3_kill (tracers, spiral into the sea, SKY CLEAR; 3.52 s). The COMPLETED show
# must start 3.5 s after the 4th shot (the show restarts the mode_finish timer at 1.5 s), not at
# 2 s. Expected: no flash between the parts, nor between m3_kill and COMPLETED.
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
since_start = pin.mark()
pin.trigger("start_mode_3")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_3", timeout=10)
# shoot after the mode start slide, or the first shot is hidden under it
pin.wait_event("slide_mode_3_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")

PARTS = {1: "m3_takeoff", 2: "m3_chase", 3: "m3_sight"}
for n in (1, 2, 3):
    since = pin.mark()
    pin.tap(f"s_pen_{n}")
    pin.wait_event(f"slide_{PARTS[n]}_created", timeout=5, since=since)
    pin.note(f"pen shot {n}: {PARTS[n]}, m3shotmade = {pin.eval('current_player.m3shotmade')}")
    pin.wait(3.6)                          # the show is 3.0 s
since = pin.mark()
pin.tap("s_pen_1")
pin.wait_event("slide_m3_kill_created", timeout=5, since=since)
t_kill = time.time()
pin.note(f"pen shot 4: m3_kill, m3shotmade = {pin.eval('current_player.m3shotmade')}")
pin.wait_event("mode_3_completed", timeout=8, since=since)
pin.note(f"mode_3_completed {time.time() - t_kill:.2f} s after m3_kill (expected ~3.5)")
pin.wait_mode("mode_3", active=False, timeout=5)
pin.wait(4)
