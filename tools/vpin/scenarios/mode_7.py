# mode_7 (torpedoes): three torpedo shots. Each plays mode_7_shot_made: the torpedo picture,
# the earned torpedoes in place and the new one launching (1 s), then TORPEDO LOADED on black
# at 1.2 s. Expected: shot 1 launches torpedo 1; shot 2 shows 1 in place and launches 2; ...
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
pin.trigger("start_mode_7")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_7", timeout=10)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")
for n in (1, 2, 3):
    since = pin.mark()
    pin.tap("s_torpedo")
    pin.wait_event("slide_mode_7_shot_made_created", timeout=5, since=since)
    pin.note(f"torpedo shot {n}: m7shotmade = {pin.eval('current_player.m7shotmade')}")
    pin.wait(4)                            # the show is 3 s
