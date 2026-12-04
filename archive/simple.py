import numpy as np
import matplotlib.pyplot as plt
import math

#Modeling golf ball flight using Euler's Method, ignoring spin and drag

# constant values 
GRAVITY = -9.81               # m/s^2
LAUNCH_ANGLE = 12             # degrees
BALL_SPEED = 175 * 0.44704    # mph -> m/s
POSITION_INITIAL = 0
METERS_TO_YARDS = 1 / 0.9144

# helper functions
cosd = lambda theta: math.cos(np.deg2rad(theta))
sind = lambda theta: math.sin(np.deg2rad(theta))

VX = BALL_SPEED * cosd(LAUNCH_ANGLE)
VY = BALL_SPEED * sind(LAUNCH_ANGLE)

y_pos = lambda t: 0.5 * GRAVITY * t**2 + VY * t + POSITION_INITIAL
x_pos = lambda t: VX * t

t_land = -2 * VY / GRAVITY
t = np.linspace(0, t_land, 500)

plt.plot(x_pos(t) * METERS_TO_YARDS, y_pos(t) * METERS_TO_YARDS, "r--")
plt.xlabel("distance (yd)"); plt.ylabel("height (yd)")
plt.show()