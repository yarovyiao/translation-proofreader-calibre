"""Read-only, local hints for suspicious boundaries in the review editors."""

import re
from difflib import SequenceMatcher


# Unlike [ \t], this also accepts a non-breaking space on an otherwise empty
# line. Zero-width characters are deliberately not treated as separators.
PARAGRAPH_SEPARATOR_RE = re.compile(r'\n[^\S\n]*\n+')
WHITESPACE_LINE_RE = re.compile(r'(?m)^[ \t\u00a0\u200b\ufeff]+$')


def paragraph_spans(text):
    """Return nonempty paragraphs as (start, end) offsets in the input text."""
    text = str(text or '')
    if not text.strip():
        return []
    start = len(text) - len(text.lstrip())
    end = len(text.rstrip())
    spans = []
    for separator in PARAGRAPH_SEPARATOR_RE.finditer(text, start, end):
        if text[start:separator.start()].strip():
            spans.append((start, separator.start()))
        start = separator.end()
    if text[start:end].strip():
        spans.append((start, end))
    return spans


def _comparable(text):
    return ' '.join(re.findall(r'\w+', text.casefold(), flags=re.UNICODE))


def _substantial_match(source, target):
    if not source or not target:
        return False
    if source == target:
        return True
    if abs(len(source) - len(target)) > max(len(source), len(target)) * 0.30:
        return False
    # Work on bounded samples: this check also runs while a user is typing.
    def sample(value):
        return value if len(value) <= 1000 else value[:500] + value[-500:]
    return SequenceMatcher(
        None, sample(source), sample(target), autojunk=False
    ).ratio() >= 0.82


def repeated_opening_spans(previous_text, current_text, maximum=8):
    """Find a substantial target-language suffix/prefix repeated across chunks.

    This is intentionally target-to-target comparison, not a claim that two
    different-language paragraphs have the same meaning.
    """
    previous = paragraph_spans(previous_text)
    current = paragraph_spans(current_text)
    limit = min(maximum, len(previous), len(current))
    for count in range(limit, 0, -1):
        left = [
            _comparable(previous_text[start:end])
            for start, end in previous[-count:]
        ]
        right = [
            _comparable(current_text[start:end])
            for start, end in current[:count]
        ]
        if sum(map(len, right)) < 110:
            continue
        if count == 1 and len(right[0]) < 160:
            continue
        if all(_substantial_match(source, target)
               for source, target in zip(left, right)):
            return current[:count]
    return []


def editor_diagnostics(text, expected_count, previous_text=''):
    """Return visible highlight spans and paragraph counts; never edit text."""
    text = str(text or '')
    whitespace = [match.span() for match in WHITESPACE_LINE_RE.finditer(text)]
    return {
        'paragraphs': len(paragraph_spans(text)),
        'expected': int(expected_count),
        'repeated': repeated_opening_spans(previous_text, text)
        if previous_text else [],
        'whitespace': whitespace,
    }
