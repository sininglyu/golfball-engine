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

# Aerodynamic fits, tuned so tour-average driver, 7-iron and pitching wedge
# shots land within a few yards of real launch-monitor carry and apex.
LIFT_MAX = 0.30                         # lift coefficient levels off here
LIFT_SPIN_SCALE = 0.12                  # spin ratio where lift reaches ~63% of LIFT_MAX
DRAG_SPIN_FACTOR = 0.25                 # extra drag coefficient per unit of spin ratio


class Ball:
    # golf ball properties
    MASS = 0.04593                # kg
    CROSS_SECTION = 0.00143       # m^2
    RADIUS = 0.02134              # m

    def __init__(self, speed_mph, launch_deg, spin_rpm=0, spin_axis_deg=0,
                 aim_deg=0, drag_coefficient=0.20, drag=True, lift=True):
        """
        speed_mph:     ball speed off the club
        launch_deg:    vertical launch angle (up from the ground)
        spin_rpm:      total spin rate
        spin_axis_deg: tilt of the spin axis. 0 = pure backspin,
                       + curves right (fade/slice), - curves left (draw/hook)
        aim_deg:       horizontal start direction. 0 = at the target, + = right
        drag_coefficient: drag of a non-spinning ball; spin adds to it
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

    def spin_ratio(self, speed, spin):
        """how fast the ball's surface spins compared to how fast it's moving"""
        return self.RADIUS * spin / speed

    def lift_coefficient(self, speed, spin):
        """rises quickly with spin, then levels off at LIFT_MAX"""
        return LIFT_MAX * (1 - math.exp(-self.spin_ratio(speed, spin) / LIFT_SPIN_SCALE))

    def drag_coefficient_at(self, speed, spin):
        """drag grows with spin, which matters most for high-spin wedges"""
        return self.drag_coefficient + DRAG_SPIN_FACTOR * self.spin_ratio(speed, spin)

    def get_acceleration(self, velocity, spin):
        acceleration = GRAVITY.copy()
        speed = np.linalg.norm(velocity)

        if self.use_drag:
            # opposite the velocity, stronger when the ball spins faster
            CD = self.drag_coefficient_at(speed, spin)
            acceleration -= self.k * CD * speed * velocity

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

    @property
    def land_angle(self):
        """how steeply the ball comes down, in degrees above the ground"""
        dx = self.xs[-1] - self.xs[-2]
        dy = self.ys[-1] - self.ys[-2]
        dz = self.zs[-1] - self.zs[-2]
        return math.degrees(math.atan2(-dy, math.hypot(dx, dz)))
