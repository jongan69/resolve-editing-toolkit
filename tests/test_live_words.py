import unittest
from rr_live_words import legacy_frames, live_expression
from rr_caption_style import plan

class LiveWordsTest(unittest.TestCase):
    def test_legacy_roundtrip(self):
        for text, frames in [('Hello!', [5]), ('We’re live.', [2, 17]), ('Leave on three.', [4, 6, 28])]:
            with self.subTest(text=text):
                self.assertEqual(legacy_frames(plan(text, frames)), frames)

    def test_cannot_replace_other_animation(self):
        for expr in [None, 'time / 20', 'iif(time < 2, 0, 0.8)', 'iif(time < 3, 0, 1))', 'iif(time < 3, 0, iif(time < 2, 0.5, 1))']:
            with self.subTest(expr=expr):
                self.assertIsNone(legacy_frames(expr))

    def test_comp_local_timing_not_compiled_from_text(self):
        expr = live_expression([-8, 5, 42])
        self.assertTrue(expr.startswith(':'))
        self.assertIn('{-8,5,42}', expr)
        self.assertIn('self.StyledText.Value', expr)

    def test_reject_invalid_anchors(self):
        for v in ([],[2,2],[3,1],[3.5],[True]):
            with self.subTest(v=v), self.assertRaises(ValueError):
                live_expression(v)
