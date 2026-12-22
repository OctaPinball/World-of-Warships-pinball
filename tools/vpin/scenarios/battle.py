# Battle: five drop target hits ready the battle, the citadel starts it (battle_start, a 2 s
# placeholder slide, then
# the battle mode with battle_slide). The ship HP bar (ValueBinding on ship_hp_animation) must
# shrink with each damage hit.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
for _ in range(5):
    pin.tap("s_drop_target", after=0.6)
pin.wait(1)
pin.tap("s_citadel")
pin.wait_mode("battle", timeout=20)
pin.wait(3)
for s in ("s_pen_1", "s_pen_2", "s_torpedo", "s_pen_3", "s_citadel"):
    pin.note(f"before {s}: ship_hp = {pin.eval('current_player.ship_hp')}")
    pin.tap(s, after=2.0)
pin.note(f"ship_hp = {pin.eval('current_player.ship_hp')}")
pin.wait(2)
