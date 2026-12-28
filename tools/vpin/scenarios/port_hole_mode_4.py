# Main hole during mode_4 (smoke generator): the ball in the main hole is the mode_4 shot.
# Phase 1 of the queue plays sh_mode_4_shot_made (m4_load since 2026-12-27, 3.0 s) and ends on
# mode_4_shot_made_end (2026-12-22); before, it waited for a slide that never came and the
# ball stayed in the hole. Two shots: each must end the queue and eject the ball.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.trigger("start_mode_4")
pin.trigger("mode_will_enabled")               # what mode_lit posts with the start event
pin.wait_mode("mode_4", timeout=5)
pin.wait(8)                                    # mode start show
for n in (1, 2):
    since = pin.mark()
    pin.sw("s_main_hole", 1)                   # the ball drops into the main hole
    pin.wait_event("start_port_queue", timeout=8, since=since)
    pin.wait_event("mode_4_shot_made_end", timeout=8, since=since)
    pin.wait_event("end_port_queue", timeout=10, since=since)
    pin.wait_event("balldevice_bd_main_hole_ball_eject_success", timeout=10, since=since)
    pin.note(f"shot {n}: queue ended, ball ejected; m4shotmade = {pin.eval('current_player.m4shotmade')}")
    pin.wait(2)
    pin.tap("s_bumper_2")
