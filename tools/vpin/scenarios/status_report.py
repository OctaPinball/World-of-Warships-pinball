# Status report (flipper cradle): holding a flipper for 3 s posts flipper_cradle, which plays
# status_report_scores with its widgets (config_support_status_report.yaml); releasing removes
# it. Expected frames: the score slide, then the status report pages, then the score again.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")                      # ball is on the playfield
pin.wait(1)
since = pin.mark()
pin.sw("s_left_flipper", 1)
pin.wait_event("flipper_cradle", timeout=6, since=since)
pin.wait(5)                                # let the status report pages run
pin.sw("s_left_flipper", 0)
pin.wait_event("flipper_cradle_release", timeout=3, since=since)
pin.wait(2)
