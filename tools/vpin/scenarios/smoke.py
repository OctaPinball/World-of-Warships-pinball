# Smoke test: a game starts, the ball is launched, a few playfield switches, the ball drains.
# (s_right_inlane is avoided: it is a test shortcut that starts the mode wizard.)
# Run: python tools/vpin/vpin.py run tools/vpin/scenarios/smoke.py   (`pin` is the vpin.Pin)

pin.start_game()
pin.wait(2)
pin.plunge()
pin.wait(2)
for s in ["s_bumper_1", "s_bumper_2", "s_left_slingshot", "s_spinner", "s_bumper_3"]:
    pin.tap(s, after=0.5)
pin.note(f"score = {pin.eval('current_player.score')}")
pin.wait(2)
since = pin.mark()
pin.drain()
pin.wait_event("ball_ending", timeout=20, since=since)
pin.wait(3)
pin.note(f"modes: {sorted(m for m in pin.modes if m)}")
