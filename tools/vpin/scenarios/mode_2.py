# mode_2 (DEF. AA) shot made, variant A (2026-12-28): every jet bumper hit shoots down one bomber
# in mode_2_shot_made_slide's scripted widget m2_air_defense (scripts/m2_air_defense.gd), 4 waves
# of 5 = 20 hits. The widget prints one "[m2_air_defense] shot N" line per plane to the Godot
# output, so the report can count that every hit killed exactly one plane.
# Checks, in this order:
#   1. single hits (wave 1, dawn), 0.6 s apart
#   2. a gap > 2 s: the slide goes; the next hit brings it back with the same wave (shot 4 must
#      be "wave 1 plane ..", not a full formation again)
#   3. a fast burst of 4 hits within 0.5 s (several planes fall together), clearing wave 1 at its
#      5th plane -> WAVE 1/4 DOWN, wave 2 flies in
#   4. the bomb's global award (mglobalcalculate): 4 planes at once from all 4 mounts
#   5. hits up to the 20th; the finale m2_final 1.2 s after it, mode_2_completed 4.0 s after it
# Expected: m2shotmade 20, 20 "shot" lines numbered 1..20, no GMC warnings, no flash.
import time
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")                    # the ball is in play (as in the other mode scenarios)
# mode_lit starts a mode with these two events; the second enables the mode shots.
since_start = pin.mark()
pin.trigger("start_mode_2")
pin.trigger("mode_will_enabled")
pin.wait_mode("mode_2", timeout=10)
pin.wait_event("slide_mode_2_start_removed", timeout=12, since=since_start)
pin.wait(0.3)
end = time.time() + 20
while time.time() < end and pin.eval("current_player.mode_shot_enabled") != 1:
    pin.wait(0.5)
pin.note(f"mode_shot_enabled = {pin.eval('current_player.mode_shot_enabled')}")
bumpers = ["s_bumper_1", "s_bumper_2", "s_bumper_3"]


def hits(n, gap):
    for i in range(n):
        pin.tap(bumpers[i % 3], hold=0.04, after=gap)


def made():
    return pin.eval("current_player.m2shotmade")


# 1. three single hits
since = pin.mark()
hits(3, 0.6)
pin.wait_event("slide_mode_2_shot_made_slide_created", timeout=3, since=since)
pin.note(f"1. three single hits: m2shotmade = {made()}")
# 2. the 2 s gap: the slide goes, then comes back with wave 1 (2 planes left)
since = pin.mark()
pin.wait_event("slide_mode_2_shot_made_slide_removed", timeout=4, since=since)
pin.note("2. slide removed after the 2 s silence")
pin.wait(0.8)
since = pin.mark()
hits(1, 0.1)
pin.wait_event("slide_mode_2_shot_made_slide_created", timeout=3, since=since)
pin.note(f"2. slide back: m2shotmade = {made()} (wave 1, one plane left)")
pin.wait(1.0)
# 3. a burst of 4 within ~0.5 s: wave 1's last plane + 3 of wave 2
hits(4, 0.12)
pin.note(f"3. burst of 4: m2shotmade = {made()} (expected 8)")
pin.wait(1.5)
# 4. the global award: 4 planes at once
pin.trigger("mglobalcalculate")
pin.wait(0.3)
pin.note(f"4. global award: m2shotmade = {made()} (expected 12), m2global = {pin.eval('current_player.m2global')}")
pin.wait(1.5)
# 5. up to the 20th (one more than needed: it must not count past 20)
since = pin.mark()
hits(7, 0.35)
pin.wait(0.6)
since_last = pin.mark()
t20 = time.time()
hits(2, 0.1)
pin.note(f"5. m2shotmade = {made()} (expected 20), modeshotremaining = {pin.eval('current_player.modeshotremaining')}")
pin.wait_event("slide_m2_final_created", timeout=4, since=since_last)
pin.note(f"5. m2_final {time.time() - t20:.2f} s after the 20th hit (expected ~1.2)")
pin.wait_event("mode_2_completed", timeout=8, since=since_last)
pin.note(f"5. mode_2_completed {time.time() - t20:.2f} s after the 20th hit (expected ~4.0)")
pin.wait_mode("mode_2", active=False, timeout=5)
pin.wait(4)
