# mode_1 (REPAIR PARTY): four hits on the damage targets (s_dmg_1..7, tag take_dmg -> sw_take_dmg;
# the m1_delay counter takes hits within 1 s as one). Shots 1-3 play sh_mode_1_shot_made: m1_charge
# (the impact on our cruiser, the damage control team: 1 leak + welding, 2 fire + hoses, 3 the turret
# on deck; the 4-compartment silhouette, LEAK SEALED / FIRE OUT / TURRET FIXED + the blinking value;
# 4.55 s). Shot 4 plays sh_mode_1_final: m1_final (the last hit, the engine room repair, the sweep,
# the cruiser bursts out of the smoke with the HP bar, SHIP RESTORED; 8.0 s), then the COMPLETED
# show must start 8.0 s after the shot (the mode_finish_m1 timer; the finale was slowed down to 8.0 s), not at 2 s.
# Expected: no flash between m1_final and COMPLETED.
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
# mode_lit starts a mode with these two events (achievement events_when_started); the
# second one enables the mode shots (mode_manager.yaml: mode_shot_enabled = 1).
since_start = pin.mark()
pin.trigger("start_mode_1")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_1", timeout=10)
# shoot after the mode start slide, or the first shot is hidden under it
pin.wait_event("slide_mode_1_start_removed", timeout=10, since=since_start)
pin.wait(0.3)
end = time.time() + 20                     # the mode start show enables the shots
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")

for n in (1, 2, 3):
    since = pin.mark()
    pin.tap(f"s_dmg_{n}")
    pin.wait_event("slide_m1_charge_created", timeout=5, since=since)
    pin.note(f"hit {n}: m1_charge, m1shotmade = {pin.eval('current_player.m1shotmade')}")
    pin.wait(5.1)                          # the show is 4.55 s
since = pin.mark()
pin.tap("s_dmg_4")
pin.wait_event("slide_m1_final_created", timeout=5, since=since)
t_final = time.time()
pin.note(f"hit 4: m1_final, m1shotmade = {pin.eval('current_player.m1shotmade')}")
pin.wait_event("mode_1_completed", timeout=12, since=since)
pin.note(f"mode_1_completed {time.time() - t_final:.2f} s after m1_final (expected ~8.0)")
pin.wait_mode("mode_1", active=False, timeout=5)
pin.wait(4)
