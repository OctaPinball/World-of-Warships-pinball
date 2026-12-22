# Capture (capture.yaml): each capture shot (tag capture: s_left_ramp_made, s_right_ramp_made)
# plays capturing_slide (expire 1 s) and its show puts active_capturing_widget_N_1, then at
# 0.58 s _N_2 (expire 1 s since 2026-12-22, it used to get a remove for a slide already gone).
# Expected: no "Unable to add/remove widget" warning; the letters advance per shot.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
for s in ("s_left_ramp_made", "s_right_ramp_made", "s_left_ramp_made"):
    pin.tap(s, after=3.0)
pin.wait(2)
