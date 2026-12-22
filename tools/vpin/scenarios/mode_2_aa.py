# mode_2 (AA fire): bumper hits during mode_2 add the AA slide check / AA fire widgets. The
# fix of 2026-12-22 reordered sw_bumper_hit so no widget goes to a slide not yet on display:
# the report must show no "Unable to add widget" warning.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.trigger("start_mode_2")
pin.wait_mode("mode_2", timeout=10)
pin.wait(6)                                # mode start show
for i in range(8):
    pin.tap(["s_bumper_1", "s_bumper_2", "s_bumper_3"][i % 3], after=0.6)
pin.wait(4)
