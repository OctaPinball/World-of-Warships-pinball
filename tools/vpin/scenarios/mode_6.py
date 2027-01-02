# mode_6 (HYDROAC. SEARCH): four damage target hits (s_ricochet_1..4, tag dmg_target). Shots 1-3
# play sh_mode_6_shot_made: m6_load (sonar scope: a ping ring, the echo comes back from the new
# contact; then BRG/RNG, its pip and the value blink together; 3.0 s). Shot 4 plays
# sh_mode_6_ready: m6_ready (the 4th ping slows, cut at 0.8 s to the underwater cross-section,
# the wave reveals the sub and torpedoes, red outline + value from 2.0 s; 3.5 s), then the
# COMPLETED show must start 3.5 s after the shot (the show restarts the mode_finish timer at
# 1.5 s), not at 2 s. Expected: shot n lights contact n and pip n; no flash between m6_ready and
# the COMPLETED slide.
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
since_start = pin.mark()
pin.trigger("start_mode_6")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_6", timeout=10)
# shoot after the mode start slide (priority 700), or the first shot is hidden under it
pin.wait_event("slide_mode_6_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")
targets = ["s_ricochet_1", "s_ricochet_2", "s_ricochet_3", "s_ricochet_4"]
for n in (1, 2, 3):
    since = pin.mark()
    pin.tap(targets[n - 1])
    pin.wait_event("slide_m6_load_created", timeout=5, since=since)
    pin.note(f"target shot {n}: m6_load, m6shotmade = {pin.eval('current_player.m6shotmade')}")
    pin.wait(3.6)                          # the show is 3.0 s
since = pin.mark()
pin.tap(targets[3])
pin.wait_event("slide_m6_ready_created", timeout=5, since=since)
t_ready = time.time()
pin.note(f"target shot 4: m6_ready, m6shotmade = {pin.eval('current_player.m6shotmade')}")
pin.wait_event("mode_6_completed", timeout=8, since=since)
pin.note(f"mode_6_completed {time.time() - t_ready:.2f} s after m6_ready (expected ~3.5)")
pin.wait_mode("mode_6", active=False, timeout=5)
pin.wait(4)
