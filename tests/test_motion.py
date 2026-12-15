import unittest
from rr_motion_style import window

class MotionTests(unittest.TestCase):
    def test_relative_tail(self):
        self.assertEqual(window(100, 30, .3, True),(90,9))

    def test_start_and_clamp(self):
        self.assertEqual(window(5, 60, 1, False),(0,4))

    def test_reject_nan_and_zero(self):
        for args in ((1,30,.3,False),(20,float("nan"),.3,False),(20,30,float("nan"),True)):
            with self.assertRaises(ValueError):
                window(*args)
