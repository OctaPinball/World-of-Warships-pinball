# High Caliber: three locks -> HC multiball -> super (jackpots_lit_complete shortcut) -> the multiball ends
# during the super. Checks the HC music wiring by its events: it starts on
# mode_hc_multiball_started and must stop on mode_hc_lock_lit_started (game.yaml).
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
for n in (1, 2, 3):
    pin.tap("s_left_ramp_made", after=0.5)     # light the lock (both lock lit shots)
    pin.tap("s_right_ramp_made", after=1.0)
    since = pin.mark()
    pin.sw(f"s_lock_{n}", 1)                   # a ball enters the lock
    pin.wait_event("multiball_lock_high_caliber_locked_ball", timeout=5, since=since)
    pin.note(f"locked {n}")
    pin.wait(3)
    if n < 3:
        pin.plunge()                           # the replacement ball
        pin.wait(2)
        pin.tap("s_bumper_2")
pin.wait_mode("hc_multiball", timeout=15)
pin.wait(3)
pin.plunge()
pin.wait(6)
# The HC state machine (config_logic.yaml) goes jackpot -> superjackpot on jackpots_lit_complete;
# its show sh_jackpot_to_super then stops hc_multiball (stop_jackpot).
pin.trigger("jackpots_lit_complete")
pin.wait_mode("hc_multiball_super", timeout=10)
pin.wait_mode("hc_multiball", active=False, timeout=15)
pin.wait(4)
# A ball goes into the super hold (bd_hc_lock) during the super, as in a real game: without a
# held ball the super ends with award_no_super_jackpot, nothing posts exit_super_phase and the
# HC never closes (game logic gap found 2026-12-22, reported to the user, not fixed here).
since_hold = pin.mark()
pin.sw("s_lock_1", 1)
pin.wait_event("ball_hold_super_hold_held_ball", timeout=5, since=since_hold)
pin.wait(2)
since = pin.mark()
for _ in range(3):                             # balls drain until the multiball ends
    pin.drain()
    pin.wait(2)
    if pin.saw_event("multiball_high_caliber_multiball_ended", since):
        break
# After the multiball ends in the super the game runs a 15 s super countdown first
# (waiting_for_hc_super), then multiball_high_caliber_multiball_ended_confirmed.
pin.wait_event("mode_hc_lock_lit_started", timeout=35, since=since)
pin.note("HC over: hc_lock_lit started (the music stop event)")
pin.wait(4)
