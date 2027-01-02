# mode_5 (ENGINE BOOST): four orbit shots (left loop: s_left_loop_made; right loop: the
# s_right_loop_pre -> s_right_loop_made sequence posts right_loop_hit). Shots 1-3 play
# sh_mode_5_shot_made: m5_load (engine order telegraph: the pointer slams to SLOW / HALF / FULL,
# the bell rings; at 1.2 s the engine room, pistons faster each shot, <ORDER> AHEAD + the
# blinking value; 3.0 s). Shot 4 plays sh_mode_5_ready: m5_ready (the telegraph slams to FLANK,
# at 0.72 s our destroyer races over the scrolling sea, FLANK SPEED, the value blinks below from
# 2.56 s; 3.5 s), then the COMPLETED show must start 3.5 s after the shot (the show restarts the
# mode_finish timer at 1.5 s), not at 2 s. Expected: no flash between m5_ready and COMPLETED.
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
since_start = pin.mark()
pin.trigger("start_mode_5")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_5", timeout=10)
# shoot after the mode start slide (priority 700), or the first shot is hidden under it
pin.wait_event("slide_mode_5_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")


def orbit(n):
    if n % 2:                              # odd shots: the left loop
        pin.tap("s_left_loop_made")
    else:                                  # even shots: the right loop (switch sequence)
        pin.tap("s_right_loop_pre")
        pin.wait(0.15)
        pin.tap("s_right_loop_made")


for n in (1, 2, 3):
    since = pin.mark()
    orbit(n)
    pin.wait_event("slide_m5_load_created", timeout=5, since=since)
    pin.note(f"orbit shot {n}: m5_load, m5shotmade = {pin.eval('current_player.m5shotmade')}")
    pin.wait(3.6)                          # the show is 3.0 s
since = pin.mark()
orbit(4)
pin.wait_event("slide_m5_ready_created", timeout=5, since=since)
t_ready = time.time()
pin.note(f"orbit shot 4: m5_ready, m5shotmade = {pin.eval('current_player.m5shotmade')}")
pin.wait_event("mode_5_completed", timeout=8, since=since)
pin.note(f"mode_5_completed {time.time() - t_ready:.2f} s after m5_ready (expected ~3.5)")
pin.wait_mode("mode_5", active=False, timeout=5)
pin.wait(4)
