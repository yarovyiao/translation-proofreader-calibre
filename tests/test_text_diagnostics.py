"""Run with python tests/test_text_diagnostics.py (no Calibre needed)."""

import importlib.util
import unittest
from pathlib import Path


module_path = Path(__file__).resolve().parents[1] / 'text_diagnostics.py'
spec = importlib.util.spec_from_file_location('text_diagnostics', module_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TextDiagnosticsTests(unittest.TestCase):
    def test_repeated_opening_is_highlighted_without_changing_text(self):
        earlier = (
            'The first substantial translated paragraph is here.\n\n'
            'Another paragraph explains what happened to the characters.\n\n'
            'A third paragraph introduces the next event in the same scene.'
        )
        current = (
            'Another paragraph explains what happened to the characters!\n\n'
            'A third paragraph introduces the next event in the same scene.\n\n'
            'Now the new part begins with a different event entirely.'
        )
        result = module.editor_diagnostics(current, 3, earlier)
        self.assertEqual(len(result['repeated']), 2)
        self.assertEqual(
            current[slice(*result['repeated'][0])],
            'Another paragraph explains what happened to the characters!',
        )
        self.assertEqual(result['paragraphs'], 3)
        self.assertEqual(current.count('paragraph'), 2)

    def test_invisible_separator_is_flagged_and_nbsp_is_tolerated(self):
        text = 'First paragraph.\n\u00a0\nSecond paragraph.'
        result = module.editor_diagnostics(text, 2)
        self.assertEqual(result['paragraphs'], 2)
        self.assertEqual(
            text[slice(*result['whitespace'][0])], '\u00a0'
        )
        zero_width = 'First paragraph.\n\u200b\nSecond paragraph.'
        result = module.editor_diagnostics(zero_width, 2)
        self.assertEqual(result['paragraphs'], 1)
        self.assertEqual(len(result['whitespace']), 1)

    def test_short_repeated_footer_is_not_a_false_alarm(self):
        result = module.editor_diagnostics(
            'OceanofPDF.com\n\nNew content.', 2,
            'Previous content.\n\nOceanofPDF.com',
        )
        self.assertEqual(result['repeated'], [])

    def test_long_paragraph_with_minor_rewording_is_still_detected(self):
        earlier = 'Many repeated ordinary words in a long paragraph. ' * 150
        current = earlier.replace('ordinary', 'normal', 1)
        self.assertEqual(
            module.repeated_opening_spans(earlier, current),
            [(0, len(current.rstrip()))],
        )


suite = unittest.defaultTestLoader.loadTestsFromTestCase(TextDiagnosticsTests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful():
    raise SystemExit(1)
