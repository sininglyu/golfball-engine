from Ball import Ball
from animate import animate

shots = {
    "no air":      Ball(175, 12, drag=False, lift=False),
    "drag only":   Ball(175, 12, lift=False),
    "drag + spin": Ball(175, 12, spin_rpm=2500),
}

for name, ball in shots.items():
    ball.simulate(dt=0.001)
    print(f"{name:12}  carry {ball.carry_yards:5.0f} yd  "
          f"apex {ball.apex_yards:4.1f} yd  time {ball.flight_time:.2f} s")

animate(shots)                          # side by side
# animate(shots, side_by_side=False)    # all on one plot
# animate(shots, speed=0.5)             # slow motion
# animate(shots, save="flight.gif")     # also save a GIF (needs pillow)
