# High Caliber effects: a jackpot hit plays fire_start_1 then the looping fire_1 (yaml fps 5),
# a double jackpot plays hajotest_izzo_1 (yaml fps 4) among others (sh_jackpot_1,
# sh_double_jackpot_1). Frames must show them animating at that pace.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
for n in (1, 2, 3):
    pin.tap("s_left_ramp_made", after=0.5)
    pin.tap("s_right_ramp_made", after=1.0)
    since = pin.mark()
    pin.sw(f"s_lock_{n}", 1)
    pin.wait_event("multiball_lock_high_caliber_locked_ball", timeout=5, since=since)
    pin.wait(3)
    if n < 3:
        pin.plunge()
        pin.wait(2)
        pin.tap("s_bumper_2")
pin.wait_mode("hc_multiball", timeout=15)
pin.wait(6)
pin.trigger("jackpot_1_unlit_hit")
pin.wait(4)
pin.trigger("spot_double_jackpot_1")
pin.wait(5)
