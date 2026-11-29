import matplotlib.pyplot as plt
import numpy as np
from Ball import Ball, METERS_TO_YARDS

shots = {
    "no air":      Ball(175, 12, drag=False, lift=False),
    "drag only":   Ball(175, 12, lift=False),
    "drag + spin": Ball(175, 12, spin_rpm=2500),
}

for name, ball in shots.items():
    ball.simulate()
    print(f"{name:12}  carry {ball.carry_yards:5.0f} yd  "
          f"apex {ball.apex_yards:4.1f} yd  time {ball.flight_time:.2f} s")
    plt.plot(np.array(ball.xs) * METERS_TO_YARDS,
             np.array(ball.ys) * METERS_TO_YARDS, label=name)

plt.xlabel("distance (yd)"); plt.ylabel("height (yd)")
plt.legend(); plt.axis("equal")
plt.show()