import numpy as np
import matplotlib.pyplot as plt
import math

# including drag now

# constant values 
GRAVITY = -9.81               # m/s^2
LAUNCH_ANGLE = 12             # degrees
BALL_SPEED = 230 * 0.44704    # mph -> m/s
Y0 = 0
X0 = 0
SPIN = 3000 * 1/60 * 2 * math.pi
METERS_TO_YARDS = 1 / 0.9144
DRAG_COEFFICIENT = 0.25
RADIUS = 0.02134
LIFT_COEFFICIENT = 0.2
AIR_DENSITY = 1.225           # kg/m^3
CROSS_SECTION = 0.00143       # m^2
MASS = 0.04593                # kg
y_pos = Y0
x_pos = X0

# helper functions
cosd = lambda theta: math.cos(np.deg2rad(theta))
sind = lambda theta: math.sin(np.deg2rad(theta))
R = lambda velocity, speed: 0.5 * DRAG_COEFFICIENT * AIR_DENSITY * CROSS_SECTION * velocity * speed

OMEGA = np.array([0, 0, SPIN])   # +z spin = backspin for a ball moving in +x

def F(Vx, Vy, speed):
    v = np.array([Vx, Vy, 0])
    direction = np.cross(OMEGA, v) / (np.linalg.norm(np.cross(OMEGA, v)))   # unit vector ⟂ to v
    return 0.5 * LIFT_COEFFICIENT * AIR_DENSITY * CROSS_SECTION * speed**2 * direction

Vx = BALL_SPEED * cosd(LAUNCH_ANGLE)
Vy = BALL_SPEED * sind(LAUNCH_ANGLE)

t = 0
dt = 0.001

x_positions = []
y_positions = []

# Loop that opdates position, acceleration, and velocity
while y_pos >= 0:
    speed = np.hypot(Vx, Vy)
    lift = F(Vx, Vy, speed)
    Ax = (- R(Vx, speed) + lift[0])/ MASS
    Ay = (MASS * GRAVITY - R(Vy, speed) + lift[1]) / MASS

    x_pos = x_pos + Vx * dt + 0.5 * Ax * dt**2
    y_pos = y_pos + Vy * dt + 0.5 * Ay * dt**2
    
    Vx = Vx + Ax * dt
    Vy = Vy + Ay * dt

    # print(f"Y_pos: {y_pos}")
    # print(f"X_pos: {x_pos}")

    x_positions.append(x_pos)
    y_positions.append(y_pos)

    t += dt

print(f"Apex: {max(y_positions) * METERS_TO_YARDS} yards")
print(f"Carry: {max(x_positions) * METERS_TO_YARDS} yards")

plt.plot(np.array(x_positions) * METERS_TO_YARDS, np.array(y_positions) * METERS_TO_YARDS, "r--")
plt.xlabel("distance (yd)"); plt.ylabel("height (yd)")
plt.title("Golf ball simulation with drag and magnus force(dimples)")
plt.show()