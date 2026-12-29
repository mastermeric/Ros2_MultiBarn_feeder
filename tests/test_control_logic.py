"""Run without ROS: PYTHONPATH=src/robot_sim_demo python3 -m unittest discover -s tests -v"""
import unittest

from robot_sim_demo.control_logic import TrackState, select_tracks, approximate_twist


class TrackLogicTests(unittest.TestCase):
    def test_forward(self):
        self.assertEqual(select_tracks(0.4, 0.0), TrackState(1, 1))

    def test_turn_left(self):
        self.assertEqual(select_tracks(0.1, 0.5), TrackState(0, 1))

    def test_turn_right(self):
        self.assertEqual(select_tracks(0.1, -0.5), TrackState(1, 0))

    def test_stop(self):
        self.assertEqual(select_tracks(0.0, 0.0), TrackState(0, 0))
        self.assertEqual(approximate_twist(TrackState(0, 0)), (0.0, 0.0))


if __name__ == '__main__':
    unittest.main()
