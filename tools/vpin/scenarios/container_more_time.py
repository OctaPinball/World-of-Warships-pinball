# Container awards straight from their events: more_time plays container_time (expire 1.3 s),
# and its _removed event plays container_time_text - an MPF round trip between the two
# (section 8). add_a_ball plays sh_container_ball.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.trigger("more_time")
pin.wait(4)
pin.trigger("add_a_ball")
pin.wait(6)
