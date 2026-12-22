# Damage control party (mode 10): its value bars (dmg_con, mode time) on the slide.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.trigger("start_mode_10")
pin.wait_mode("dmg_con_party", timeout=10)
pin.wait(6)
for s in ["s_dmg_1", "s_dmg_2", "s_ricochet_1", "s_dmg_3"]:
    pin.tap(s, after=1.0)
pin.wait(5)
