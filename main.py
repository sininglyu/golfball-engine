from Ball import Ball
from animate import animate
from animate_3d import animate_3d

shots = {
    "no air":      Ball(175, 12, drag=False, lift=False),
    "drag only":   Ball(175, 12, lift=False),
    "drag + spin": Ball(175, 12, spin_rpm=5000, spin_axis_deg=-10, aim_deg=2),
}

for name, ball in shots.items():
    ball.simulate(dt=0.001)
    print(f"{name:12}  carry {ball.carry_yards:5.0f} yd  "
          f"apex {ball.apex_yards:4.1f} yd  time {ball.flight_time:.2f} s")

animate_3d(shots, rotate=False)                          # side by side
# animate(shots, side_by_side=False)    # all on one plot
# animate(shots, speed=0.5)             # slow motion
# animate(shots, save="flight.gif")     # also save a GIF (needs pillow)
