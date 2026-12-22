# Aircraft carrier: s_side_ramp_pre starts the aircraft_carrier mode (slide + plane animations).
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.wait(1)
pin.tap("s_side_ramp_pre")
pin.wait_mode("aircraft_carrier", timeout=5)
pin.wait(8)
