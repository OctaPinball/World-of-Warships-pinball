# Bomb award (main_play): three pen target hits (s_pen_N, event sw_pen_target) move the cargo
# from the port onto the ship: hit 1 lifts it, hit 2 carries it over the ship, hit 3 lowers it
# (bomb awarded). Hits that come while a step is still animating must be shown too, in order;
# after the cargo has landed (3rd step) no new animation starts in that round.
# Part 1: three separate hits. Part 2: a quick burst of three. Part 3: 1 hit, then a burst of 3.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.note("part 1: three separate hits")
for s in ("s_pen_1", "s_pen_2", "s_pen_3"):
    pin.tap(s, after=3.0)
pin.wait(3)
pin.note(f"bomb_number = {pin.eval('current_player.bomb_number')}")
pin.note("part 2: burst of three")
for s in ("s_pen_1", "s_pen_2", "s_pen_3"):
    pin.tap(s, hold=0.05, after=0.15)
pin.wait(6)
pin.note(f"bomb_number = {pin.eval('current_player.bomb_number')}")
pin.note("part 3: one hit, then a burst of three")
pin.tap("s_pen_1", after=0.6)
for s in ("s_pen_1", "s_pen_2", "s_pen_3"):
    pin.tap(s, hold=0.05, after=0.15)
pin.wait(6)
pin.note(f"bomb_number = {pin.eval('current_player.bomb_number')}")
