# Main hole queue (port_hole_manager): a ball in the main hole runs three phases: the mode_4
# shot made slides (if mode_4 runs), a mode start (if one is lit), the container award (if lit).
# Each phase ends on a slide's _removed event (section 8 of docs/gmc-slide-stacking.md).
pin.start_game()
pin.plunge()
pin.wait(2)
pin.tap("s_bumper_1")
pin.trigger("container_lanes_lit_complete")    # container lit (all five lanes)
# Without mode_4 (phase 1 is skipped); port_hole_mode_4.py covers the main hole during mode_4.
pin.wait(1)
since = pin.mark()
pin.sw("s_main_hole", 1)                       # the ball drops into the main hole
pin.wait_event("start_port_queue", timeout=8, since=since)
pin.wait_event("end_port_queue", timeout=30, since=since)
pin.wait(3)
