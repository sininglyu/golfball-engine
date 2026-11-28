import numpy as np
import matplotlib.pyplot as plt
import math

# including drag now

# constant values 
GRAVITY = -9.81               # m/s^2
LAUNCH_ANGLE = 12             # degrees
BALL_SPEED = 175 * 0.44704    # mph -> m/s
Y0 = 0
X0 = 0
METERS_TO_YARDS = 1 / 0.9144
DRAG_COEFFICIENT = 0.525
AIR_DENSITY = 1.225           # kg/m^3
CROSS_SECTION = 0.00143       # m^2
MASS = 0.04593                # kg
y_pos = Y0
x_pos = X0

# helper functions
cosd = lambda theta: math.cos(np.deg2rad(theta))
sind = lambda theta: math.sin(np.deg2rad(theta))
R = lambda velocity: 0.5 * DRAG_COEFFICIENT * AIR_DENSITY * CROSS_SECTION * velocity * BALL_SPEED

Vx = BALL_SPEED * cosd(LAUNCH_ANGLE)
Vy = BALL_SPEED * sind(LAUNCH_ANGLE)

dt = 0

while y_pos >= 0:
    Ax = - R(Vx) / MASS
    Ay = (MASS * GRAVITY - R(Vy)) / MASS

    x_pos = x_pos + Vx * dt + 0.5 * Ax * dt**2
    y_pos = y_pos + Vy * dt + 0.5 * Ay * dt**2
    
    Vx = Vx + Ax * dt
    Vy = Vy + Ay * dt

    print(f"Y_pos: {y_pos}")
    print(f"X_pos: {x_pos}")

    dt += 0.0001