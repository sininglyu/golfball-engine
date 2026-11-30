# Golf Ball Engine

A 2D golf ball flight simulator in Python. It models gravity, aerodynamic drag, and Magnus lift from backspin, then animates the shots side by side.

![Side-by-side animation of three 175 mph drives: no air, drag only, and drag + spin](assets/flight.gif)

## Results

Three drives with the same launch: 175 mph ball speed, 12° launch angle.

| Model | Carry | Apex | Flight time |
|---|---|---|---|
| No air (gravity only) | 278 yd | 14.7 yd | 3.32 s |
| Drag only | 170 yd | 11.2 yd | 2.87 s |
| Drag + spin (2500 rpm) | 291 yd | 34.1 yd | 6.83 s |

Drag on its own costs more than 100 yards. Backspin generates lift, which keeps the ball in the air more than twice as long and wins all of that distance back. Only the full model gives a flight that looks like a real drive: a high apex and around 6–7 seconds of hang time.

## Physics

The ball is a point mass moving in the x–y plane. Three forces act on it:

**Gravity**

$$a_y = -g, \quad g = 9.81\ \text{m/s}^2$$

**Drag** opposes the velocity:

$$\vec{F}_D = -\tfrac{1}{2}\rho C_D A\,|\vec{v}|\,\vec{v}$$

**Magnus lift** is perpendicular to the velocity. With backspin about the +z axis, the direction of $\hat{\omega} \times \hat{v}$ is $(-v_y,\ v_x)$:

$$\vec{F}_L = \tfrac{1}{2}\rho C_L A\,|\vec{v}|\,(-v_y,\ v_x)$$

The lift coefficient depends on the **spin ratio** $S = r\omega / |\vec{v}|$, using a simple empirical fit:

$$C_L = \begin{cases} 1.5\,S & S \le 0.1 \\ 0.09 + 0.6\,S & S > 0.1 \end{cases}$$

As the ball slows down, $S$ rises, so lift fades more slowly than drag.

### Numerical method

There's no closed-form solution once drag and lift depend on velocity, so the flight is integrated in time steps of `dt = 0.001 s`:

```
a = forces(v) / m
x += v·dt + ½·a·dt²
v += a·dt
```

The loop stops when the ball returns to the ground (`y < 0`).

### Constants

| Quantity | Value |
|---|---|
| Ball mass | 0.04593 kg |
| Ball radius | 0.02134 m |
| Cross-sectional area | 0.00143 m² |
| Air density | 1.225 kg/m³ |
| Drag coefficient | 0.22 (dimpled ball at driver speed) |

## Project structure

| File | Purpose |
|---|---|
| `Ball.py` | `Ball` class: launch conditions, forces, simulation loop, carry/apex/flight-time results |
| `animate.py` | Animates one or more simulated balls, side by side or on one plot |
| `main.py` | Defines the shots, prints results, runs the animation |
| `simple.py`, `drag.py`, `magnus.py` | Earlier standalone scripts for each model |

## Usage

Requires Python 3 with `numpy` and `matplotlib` (plus `pillow` to save GIFs):

```bash
pip install numpy matplotlib pillow
python main.py
```

Define shots with the `Ball` class:

```python
from Ball import Ball
from animate import animate

shots = {
    "low spin":  Ball(175, 12, spin_rpm=1800),
    "high spin": Ball(175, 12, spin_rpm=3500),
}
for ball in shots.values():
    ball.simulate()
    print(ball.carry_yards, ball.apex_yards, ball.flight_time)

animate(shots)                         # side by side
animate(shots, side_by_side=False)     # all on one plot
animate(shots, speed=0.5)              # slow motion
animate(shots, save="flight.gif")      # also save a GIF
```

`Ball(speed_mph, launch_deg, spin_rpm=0, drag_coefficient=0.22, drag=True, lift=True)`. Set `drag` or `lift` to `False` to turn each effect off.

## Limitations

- **Carry only.** There's no bounce or roll after landing.
- **2D only.** No sidespin, so no hooks or slices.
- **Constant coefficients.** Spin doesn't decay during flight, and the drag coefficient doesn't change with speed.
- **Still air at sea level.** No wind, altitude, or temperature effects.
