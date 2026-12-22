# Commander skill (docs/gmc-slide-stacking.md section 8): the award slide t_N_M_slide expires
# after 1.5 s and its slide_..._removed stops the mode (exit_commader_skill). If the mode's
# commander_skill_slide is still below, it shows until the mode's clear arrives (a flash).
# Events from config_keys.yaml: increase_commander_skill lights a skill, start_commander_skill
# opens the selection, select_commander_skill takes the highlighted one.
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.trigger("increase_commander_skill")
pin.wait(1)
pin.note(f"skill_lit = {pin.eval('current_player.skill_lit')}")
pin.trigger("start_commander_skill")
pin.wait_mode("commander_skill", timeout=5)
pin.wait(2)
pin.tap("s_right_flipper", after=1.0)          # move the selection once
since = pin.mark()
pin.trigger("select_commander_skill")
pin.wait_mode("commander_skill", active=False, timeout=8)
pin.wait(2)
