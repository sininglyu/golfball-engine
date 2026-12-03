# Golf Ball Engine

3D golf ball flight simulator in Python: gravity, drag, and Magnus lift from spin, with a tilted spin axis for draws and fades.

![3D animation of a straight drive, a draw and a slice](assets/flight3d.gif)

## Shot lab

`sliders.py` is an interactive window. Drag the sliders to change the shot, toggle between 2D and 3D views, play the flight in real time, and compare against a saved reference shot.

![Shot lab in 2D mode](assets/shot_lab_2d.png)
![Shot lab in 3D mode](assets/shot_lab_3d.png)

## Usage

```bash
pip install numpy matplotlib pillow
python sliders.py        # interactive shot lab
python animate_3d.py     # straight / draw / slice demo
```

```python
from Ball import Ball

ball = Ball(175, 12, spin_rpm=2500, spin_axis_deg=10).simulate()   # a fade
print(ball.carry_yards, ball.offline_yards, ball.apex_yards, ball.flight_time)
```

`Ball(speed_mph, launch_deg, spin_rpm=0, spin_axis_deg=0, aim_deg=0, drag_coefficient=0.22, drag=True, lift=True)`. A positive `spin_axis_deg` curves the ball right, a positive `aim_deg` starts it right, and `drag` / `lift` switch each force off.

## Physics

- **Drag:** $\vec{F}_D = -\tfrac{1}{2}\rho C_D A\,|\vec{v}|\,\vec{v}$
- **Lift:** $\vec{F}_L = \tfrac{1}{2}\rho C_L A\,|\vec{v}|^2\,\widehat{\omega \times v}$, where $C_L$ depends on the spin ratio $S = r\omega/|\vec{v}|$
- **Spin** decays about 4% per second
- **Integration:** fixed time steps ($dt$ = 1 ms) until the ball lands

## Limitations

Carry only (no roll), still air at sea level, and a simple lift fit that over-rewards very high spin.
