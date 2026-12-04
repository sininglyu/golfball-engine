"""Checks for the Ball simulation.  Run with:  python3.14 -m unittest -v"""
import math
import unittest

from Ball import Ball, MPH_TO_MS, METERS_TO_YARDS
from trackman import TRACKMAN


class TestPhysics(unittest.TestCase):

    def test_no_air_matches_textbook_formula(self):
        # projectile range without air: R = v^2 sin(2θ) / g
        speed = 175 * MPH_TO_MS
        expected = speed**2 * math.sin(math.radians(24)) / 9.81 * METERS_TO_YARDS
        ball = Ball(175, 12, drag=False, lift=False).simulate()
        self.assertAlmostEqual(ball.carry_yards, expected, delta=0.5)

    def test_drag_shortens_and_spin_lengthens(self):
        no_air = Ball(175, 12, drag=False, lift=False).simulate().carry_yards
        drag_only = Ball(175, 12, lift=False).simulate().carry_yards
        with_spin = Ball(175, 12, spin_rpm=2500).simulate().carry_yards
        self.assertLess(drag_only, no_air)
        self.assertGreater(with_spin, drag_only)

    def test_zero_spin_with_lift_on_equals_drag_only(self):
        a = Ball(175, 12, spin_rpm=0).simulate()
        b = Ball(175, 12, lift=False).simulate()
        self.assertAlmostEqual(a.carry_yards, b.carry_yards, places=6)


class TestCalibration(unittest.TestCase):
    """TrackMan PGA Tour averages vs the simulation at the same launch conditions."""

    # clubs the model is tuned for (woods and long irons still carry ~15-20 yd long)
    CLUBS = ["Driver", "7-iron", "8-iron", "9-iron", "PW"]

    def test_clubs_match_trackman(self):
        for club in self.CLUBS:
            tm = TRACKMAN[club]
            with self.subTest(club=club):
                ball = Ball(tm["speed"], tm["launch"], spin_rpm=tm["spin"]).simulate()
                self.assertAlmostEqual(ball.carry_yards, tm["carry"], delta=10)
                self.assertAlmostEqual(ball.apex_yards, tm["apex"], delta=4)

    def test_wedge_lands_steeper_than_driver(self):
        driver, pw = TRACKMAN["Driver"], TRACKMAN["PW"]
        d = Ball(driver["speed"], driver["launch"], spin_rpm=driver["spin"]).simulate()
        w = Ball(pw["speed"], pw["launch"], spin_rpm=pw["spin"]).simulate()
        self.assertGreater(w.land_angle, d.land_angle)

    def test_too_much_spin_costs_distance(self):
        normal = Ball(175, 12, spin_rpm=3000).simulate().carry_yards
        ballooned = Ball(175, 12, spin_rpm=6000).simulate().carry_yards
        self.assertLess(ballooned, normal)


class TestCurve(unittest.TestCase):

    def test_straight_shot_stays_on_line(self):
        ball = Ball(175, 12, spin_rpm=2500).simulate()
        self.assertAlmostEqual(ball.offline_yards, 0, places=6)

    def test_positive_axis_curves_right_negative_left(self):
        fade = Ball(175, 12, spin_rpm=2500, spin_axis_deg=10).simulate()
        draw = Ball(175, 12, spin_rpm=2500, spin_axis_deg=-10).simulate()
        self.assertGreater(fade.offline_yards, 0)
        self.assertLess(draw.offline_yards, 0)

    def test_fade_and_draw_are_mirror_images(self):
        fade = Ball(175, 12, spin_rpm=2500, spin_axis_deg=10).simulate()
        draw = Ball(175, 12, spin_rpm=2500, spin_axis_deg=-10).simulate()
        self.assertAlmostEqual(fade.offline_yards, -draw.offline_yards, places=6)
        self.assertAlmostEqual(fade.carry_yards, draw.carry_yards, places=6)

    def test_positive_aim_starts_right(self):
        ball = Ball(175, 12, spin_rpm=2500, aim_deg=3).simulate()
        self.assertGreater(ball.offline_yards, 0)


class TestSimulate(unittest.TestCase):

    def test_simulating_twice_gives_the_same_flight(self):
        ball = Ball(175, 12, spin_rpm=2500)
        ball.simulate()
        first = (ball.carry_yards, len(ball.xs))
        ball.simulate()
        self.assertEqual((ball.carry_yards, len(ball.xs)), first)

    def test_launch_spin_is_not_changed_by_simulate(self):
        ball = Ball(175, 12, spin_rpm=2500)
        before = ball.spin
        ball.simulate()
        self.assertEqual(ball.spin, before)

    def test_no_air_lands_at_launch_angle(self):
        # without air the descent mirrors the ascent
        ball = Ball(175, 12, drag=False, lift=False).simulate()
        self.assertAlmostEqual(ball.land_angle, 12, delta=0.1)

    def test_ball_ends_on_the_ground(self):
        ball = Ball(175, 12, spin_rpm=2500).simulate()
        self.assertLess(ball.ys[-1], 0)
        self.assertGreater(ball.ys[-1], -0.1)   # within 10 cm of the ground
        self.assertEqual(len(ball.xs), len(ball.ys))
        self.assertEqual(len(ball.ys), len(ball.zs))
        self.assertEqual(len(ball.zs), len(ball.ts))


if __name__ == "__main__":
    unittest.main()
