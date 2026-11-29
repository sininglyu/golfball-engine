import numpy as np
import math

# constant values 
GRAVITY = -9.81               # m/s^2
Y0 = 0
X0 = 0
MPH_TO_MS = 0.44704
RPM_TO_RADS = 1/60 * 2 * math.pi
METERS_TO_YARDS = 1 / 0.9144
LIFT_COEFFICIENT = 0.2
AIR_DENSITY = 1.225           # kg/m^3

class Ball:
    # golf ball properties
    MASS = 0.04593                # kg
    CROSS_SECTION = 0.00143       # m^2
    RADIUS = 0.02134

    def __init__(self, speed_mph, launch_deg, spin_rpm=0, 
                 drag_coefficient=0.25, drag=True, lift=True):
        speed = speed_mph * MPH_TO_MS
        angle = math.radians(launch_deg)
        
        self.vx = speed * math.cos(angle)
        self.vy = speed * math.cos(angle)
        self.spin = spin_rpm * RPM_TO_RADS
        self.drag_coefficient = drag_coefficient
        self.use_drag = drag
        self.use_lift = lift

        # trajectory, filled in by simulate()
        self.xs, self.ys, self.ts = [0.0], [0.0], [0.0]

    def lift_coefficient(self, speed):
        spin_ratio = self.RADIUS * self.spin / speed
        if spin_ratio <= 0.1:
            return 1.5 * spin_ratio
        return 0.09 + 0.6 * spin_ratio

    def get_acceleration(self, vx, vy):
        ax = 0
        ay = GRAVITY
        speed = math.hypot(vx, vy)
        k = 0.5 * AIR_DENSITY * self.CROSS_SECTION / self.MASS

        if self.use_drag:
            ax -= k * self.drag_coefficient * speed * vx
            ay -= k * self.drag_coefficient * speed * vy

        if self.use_lift and self.spin != 0:
            CL = self.lift_coefficient(speed)
            # corss product 
            ax += k * CL * speed * -vy
            ay += k * CL * speed * vx

        return ax, ay

    def simulate(self, dt=0.001):
        x = y = t = 0.0
        vx, vy = self.vy, self.vy

        while y >= 0:
            ax, ay = self.get_acceleration(vx, vy)
            x += vx * dt + 0.5 * ax * dt**2
            y += vy * dt + 0.5 * ay * dt**2

            vx += ax * dt
            vy += ay * dt
            t += dt

            self.xs.append(x)
            self.ys.append(y)
            self.ts.append(t)

        return self

    @property
    def carry_yards(self):
        return self.xs[-1] * METERS_TO_YARDS

    @property
    def apex_yards(self):
        return max(self.ys) * METERS_TO_YARDS

    @property
    def flight_time(self):
        return self.ts[-1]