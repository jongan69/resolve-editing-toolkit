import json
import unittest
from pathlib import Path
from rr_caption_style import validate, plan, composition_frames, shift_expression

class TestCaptionPlan(unittest.TestCase):
    def test_example(self):
        data = json.loads(Path("examples/featured-line.json").read_text())
        expr = validate(data)
        self.assertIn("time < 12", expr)
        self.assertIn("time < 64", expr)

    def test_requires_unique_ordered_positive_or_zero_by_word(self):
        for frames in ([-1, 15], [3, 3], [15, 3], [3], [False, 10], []):
            with self.subTest(frames=frames), self.assertRaises(ValueError):
                plan("Two words", frames)

    def test_slow_clip_rounds_up_to_next_frame(self):
        self.assertEqual(composition_frames([12, 35, 64], 100, 50), [6, 18, 32])

    def test_collision_and_last_frame_rejected(self):
        for frames in ([1, 2], [0, 98]):
            with self.assertRaises(ValueError):
                composition_frames(frames, 100, 50)

    def test_signed_offset(self):
        self.assertIn("time < -7", shift_expression(plan("One", [3]), -10))

    def test_invalid_looks_and_target(self):
        data = json.loads(Path("examples/featured-line.json").read_text())
        for override in ({"track": True}, {"clip_start":-1}, {"look":{"size":.2}}, {"look":{"unrecognized":0}}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                validate(dict(data, **override))
