import math
import numpy as np

# Coordinates (all in meters):
#   x = downrange (toward the target)
#   y = up
#   z = sideways (+z is right of the target line, as seen from behind the ball)

# constant values
GRAVITY = np.array([0.0, -9.81, 0.0])   # m/s^2
MPH_TO_MS = 0.44704
RPM_TO_RADS = 1/60 * 2 * math.pi
METERS_TO_YARDS = 1 / 0.9144
AIR_DENSITY = 1.225                     # kg/m^3
SPIN_DECAY_TIME = 25                    # s, spin falls ~4% per second


class Ball:
    # golf ball properties
    MASS = 0.04593                # kg
    CROSS_SECTION = 0.00143       # m^2
    RADIUS = 0.02134              # m

    def __init__(self, speed_mph, launch_deg, spin_rpm=0, spin_axis_deg=0,
                 aim_deg=0, drag_coefficient=0.22, drag=True, lift=True):
        """
        speed_mph:     ball speed off the club
        launch_deg:    vertical launch angle (up from the ground)
        spin_rpm:      total spin rate
        spin_axis_deg: tilt of the spin axis. 0 = pure backspin,
                       + curves right (fade/slice), - curves left (draw/hook)
        aim_deg:       horizontal start direction. 0 = at the target, + = right
        """
        speed = speed_mph * MPH_TO_MS
        launch = math.radians(launch_deg)
        aim = math.radians(aim_deg)
        tilt = math.radians(spin_axis_deg)

        self.velocity = speed * np.array([
            math.cos(launch) * math.cos(aim),
            math.sin(launch),
            math.cos(launch) * math.sin(aim),
        ])

        # Unit vector the ball spins around. Pure backspin points along +z
        # (so spin x velocity points up). Tilting it about the direction of
        # travel tips part of the lift sideways, which curves the ball.
        self.spin_axis = np.array([0.0, -math.sin(tilt), math.cos(tilt)])
        self.spin = spin_rpm * RPM_TO_RADS

        self.drag_coefficient = drag_coefficient
        self.use_drag = drag
        self.use_lift = lift
        self.k = 0.5 * AIR_DENSITY * self.CROSS_SECTION / self.MASS

        # trajectory, filled in by simulate()
        self.xs, self.ys, self.zs, self.ts = [0.0], [0.0], [0.0], [0.0]

    def lift_coefficient(self, speed, spin):
        spin_ratio = self.RADIUS * spin / speed
        if spin_ratio <= 0.1:
            return 1.5 * spin_ratio
        return 0.09 + 0.6 * spin_ratio

    def get_acceleration(self, velocity, spin):
        acceleration = GRAVITY.copy()
        speed = np.linalg.norm(velocity)

        if self.use_drag:
            # opposite the velocity
            acceleration -= self.k * self.drag_coefficient * speed * velocity

        if self.use_lift and spin != 0:
            # perpendicular to both the spin axis and the velocity
            cross = np.cross(self.spin_axis, velocity)
            norm = np.linalg.norm(cross)
            if norm > 0:
                CL = self.lift_coefficient(speed, spin)
                acceleration += self.k * CL * speed**2 * cross / norm

        return acceleration

    def simulate(self, dt=0.001):
        # start fresh so simulating twice doesn't append a second flight
        self.xs, self.ys, self.zs, self.ts = [0.0], [0.0], [0.0], [0.0]

        position = np.zeros(3)
        velocity = self.velocity.copy()
        spin = self.spin          # local copy, so self.spin stays the launch spin
        t = 0.0

        while position[1] >= 0:
            acceleration = self.get_acceleration(velocity, spin)
            position += velocity * dt + 0.5 * acceleration * dt**2
            velocity += acceleration * dt
            t += dt
            spin *= math.exp(-dt / SPIN_DECAY_TIME)   # one step's worth of decay

            self.xs.append(position[0])
            self.ys.append(position[1])
            self.zs.append(position[2])
            self.ts.append(t)

        return self

    @property
    def carry_yards(self):
        """straight-line ground distance from the tee to where it landed"""
        return math.hypot(self.xs[-1], self.zs[-1]) * METERS_TO_YARDS

    @property
    def offline_yards(self):
        """how far left (-) or right (+) of the target line it landed"""
        return self.zs[-1] * METERS_TO_YARDS

    @property
    def apex_yards(self):
        return max(self.ys) * METERS_TO_YARDS

    @property
    def flight_time(self):
        return self.ts[-1]
