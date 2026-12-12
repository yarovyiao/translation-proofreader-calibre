"""Run with QT_QPA_PLATFORM=offscreen calibre-debug -e this file."""

import importlib.util
import sys
from pathlib import Path

from qt.core import QApplication, QTextFormat


root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    'translation_proofreader', root / '__init__.py',
    submodule_search_locations=[str(root)],
)
package = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = package
spec.loader.exec_module(package)

from translation_proofreader.dialogs import ProofreaderDialog  # noqa: E402
from translation_proofreader.epub import (  # noqa: E402
    ComparisonItem, ReviewChunk, TextUnit,
)


app = QApplication([])
dialog = ProofreaderDialog(None, [])
assert ProofreaderDialog._split_values('First\n\u00a0\nSecond', 2) == [
    'First', 'Second',
]
repeated = ('A long translated paragraph with enough detail to distinguish '
            'it from a short recurring heading or page footer. ' * 2)
first = ComparisonItem(
    TextUnit(0, 0, '', '', 'First source.', None),
    TextUnit(0, 0, '', '', repeated, None), repeated,
)
second_text = repeated + '\n\nNew translated content. '
second = ComparisonItem(
    TextUnit(0, 1, '', '', 'Second source.', None),
    TextUnit(0, 1, '', '', second_text, None), second_text,
)
dialog.chunks = [ReviewChunk([first]), ReviewChunk([second])]
dialog.current_index = 1
dialog.change_row(1, 0, -1, -1)
assert len(dialog.translation_edit.extraSelections()) == 1
assert '2/1' in dialog.problem_label.text()
dialog.translation_edit.setPlainText('New translated content.')
assert not dialog.translation_edit.extraSelections()
assert not dialog.problem_label.text()
dialog.translation_edit.setPlainText('New text.\n \nMore text.')
assert dialog.translation_edit.extraSelections()[0].format.property(
    QTextFormat.Property.FullWidthSelection
)
assert '2/1' in dialog.problem_label.text()
print('Editor highlight and live refresh passed.')
