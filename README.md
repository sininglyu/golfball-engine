# Golf Ball Engine

A 3D golf ball flight simulator in Python. It models gravity, aerodynamic drag, and Magnus lift from spin, including a tilted spin axis that curves the ball into draws, fades and slices. Shots can be animated in 3D or compared side by side in 2D.

![3D animation of a straight drive, a draw and a slice](assets/flight3d.gif)

## Results

### Curving the ball

Three drives at 175 mph ball speed, 12° launch, 2500 rpm. Only the start direction and spin axis change:

| Shot | Aim | Spin axis | Carry | Offline | Apex | Flight time |
|---|---|---|---|---|---|---|
| Straight | 0° | 0° | 291 yd | 0 yd | 34.1 yd | 6.83 s |
| Draw | 3° right | −15° | 287 yd | 13 yd left | 32.8 yd | 6.67 s |
| Slice | 2° left | +25° | 280 yd | 35 yd right | 30.4 yd | 6.37 s |

Tilting the spin axis sends part of the lift sideways instead of up. That bends the ball off line, and it also costs height and carry.

### What each force does

![Side-by-side 2D animation of three 175 mph drives: no air, drag only, and drag + spin](assets/flight.gif)

Same launch (175 mph, 12°), straight at the target:

| Model | Carry | Apex | Flight time |
|---|---|---|---|
| No air (gravity only) | 278 yd | 14.7 yd | 3.32 s |
| Drag only | 170 yd | 11.2 yd | 2.87 s |
| Drag + spin (2500 rpm) | 291 yd | 34.1 yd | 6.83 s |

Drag on its own costs more than 100 yards. Backspin generates lift, which keeps the ball in the air more than twice as long and wins all of that distance back.

## Physics

### Coordinates

| Axis | Direction |
|---|---|
| x | downrange, toward the target |
| y | up |
| z | sideways; + is right of the target line, seen from behind the ball |

Position, velocity and acceleration are 3-component vectors.

### Launch velocity

The ball speed is split in two steps. The **launch angle** divides it into an upward part and a part along the ground. The **aim angle** then divides the along-the-ground part into downrange and sideways:

$$\vec{v}_0 = v_0 \begin{pmatrix} \cos(\text{launch})\cos(\text{aim}) \\ \sin(\text{launch}) \\ \cos(\text{launch})\sin(\text{aim}) \end{pmatrix}$$

### Forces

**Gravity**

$$\vec{a}_g = (0,\ -9.81,\ 0)\ \text{m/s}^2$$

**Drag** opposes the velocity:

$$\vec{F}_D = -\tfrac{1}{2}\rho C_D A\,|\vec{v}|\,\vec{v}$$

**Magnus lift** is perpendicular to both the spin axis and the velocity:

$$\vec{F}_L = \tfrac{1}{2}\rho C_L A\,|\vec{v}|^2\ \frac{\hat{\omega} \times \vec{v}}{|\hat{\omega} \times \vec{v}|}$$

The spin axis $\hat{\omega}$ starts as pure backspin along +z, so the lift points straight up. It's then tilted by the **spin axis angle** around the direction of travel:

$$\hat{\omega} = (0,\ -\sin(\text{tilt}),\ \cos(\text{tilt}))$$

A positive tilt curves the ball right (fade or slice), and a negative tilt curves it left (draw or hook). The axis stays fixed for the whole flight, as a spinning ball's axis does, like a gyroscope.

The lift coefficient depends on the **spin ratio** $S = r\omega / |\vec{v}|$, using a simple empirical fit:

$$C_L = \begin{cases} 1.5\,S & S \le 0.1 \\ 0.09 + 0.6\,S & S > 0.1 \end{cases}$$

### Numerical method

There's no closed-form solution once drag and lift depend on velocity, so the flight is integrated in time steps of `dt = 0.001 s`:

```
a = forces(v) / m
position += v·dt + ½·a·dt²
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
| `Ball.py` | `Ball` class: launch conditions, forces, simulation loop, results |
| `animate_3d.py` | 3D animation with ground shadows and a moving camera; run it directly for a demo |
| `animate.py` | 2D side-view animation, side by side or on one plot |
| `main.py` | Defines shots, prints results, runs an animation |
| `simple.py`, `drag.py`, `magnus.py` | Earlier standalone 2D scripts for each model |

## Usage

Requires Python 3 with `numpy` and `matplotlib` (plus `pillow` to save GIFs):

```bash
pip install numpy matplotlib pillow
python main.py           # your shots
python animate_3d.py     # straight / draw / slice demo
```

Define shots with the `Ball` class:

```python
from Ball import Ball
from animate import animate
from animate_3d import animate_3d

shots = {
    "straight": Ball(175, 12, spin_rpm=2500),
    "fade":     Ball(175, 12, spin_rpm=2500, spin_axis_deg=10),
    "hook":     Ball(175, 12, spin_rpm=2500, aim_deg=-2, spin_axis_deg=-20),
}
for ball in shots.values():
    ball.simulate()
    print(ball.carry_yards, ball.offline_yards, ball.apex_yards, ball.flight_time)

animate_3d(shots)                       # 3D, camera swings from behind to the side
animate_3d(shots, rotate=False)         # 3D, fixed camera (drag to rotate)
animate(shots)                          # 2D side views, side by side
animate(shots, side_by_side=False)      # 2D, all on one plot
animate_3d(shots, speed=0.5)            # slow motion (either function)
animate_3d(shots, save="flight3d.gif")  # also save a GIF (either function)
```

```python
Ball(speed_mph, launch_deg, spin_rpm=0, spin_axis_deg=0, aim_deg=0,
     drag_coefficient=0.22, drag=True, lift=True)
```

| Parameter | Meaning |
|---|---|
| `speed_mph` | Ball speed off the club |
| `launch_deg` | Vertical launch angle |
| `spin_rpm` | Total spin rate |
| `spin_axis_deg` | Spin axis tilt: 0 = pure backspin, + curves right, − curves left |
| `aim_deg` | Start direction: 0 = at the target, + = right |
| `drag`, `lift` | Set to `False` to turn each force off |

Results after `simulate()`:

| Property | Meaning |
|---|---|
| `carry_yards` | Straight-line ground distance from the tee to the landing spot |
| `offline_yards` | Distance left (−) or right (+) of the target line at landing |
| `apex_yards` | Maximum height |
| `flight_time` | Seconds in the air |

## Limitations

- **Carry only.** There's no bounce or roll after landing.
- **Constant coefficients.** Spin rate doesn't decay during flight, and the drag coefficient doesn't change with speed or spin.
- **Spin axis and aim are inputs.** They aren't derived from club face angle and swing path.
- **Still air at sea level.** No wind, altitude, or temperature effects.
