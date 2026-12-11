"""Regression checks for glossary casing and all-caps reading hints.

Run with: calibre-debug -e tests/test_case_glossary.py
"""

import importlib.util
import json
import sys
import unittest
from pathlib import Path


root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    'translation_proofreader', root / '__init__.py',
    submodule_search_locations=[str(root)],
)
package = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = package
spec.loader.exec_module(package)

from translation_proofreader.api import (  # noqa: E402
    ProofreaderClient, _source_case_hints,
)
from translation_proofreader.terminology import BookTerminology  # noqa: E402


class CaseGlossaryTests(unittest.TestCase):
    def setUp(self):
        self.terms = [
            {'source': 'undead', 'canonical': 'немертвий', 'status': 'USER'},
            {'source': 'Skystriker', 'canonical': 'Небесний Удар',
             'status': 'USER'},
            {'source': 'Black', 'canonical': 'Блек', 'status': 'USER',
             'proper_name': True},
        ]
        self.book = BookTerminology.__new__(BookTerminology)
        self.book.data = {'terms': {
            term['source'].casefold(): term for term in self.terms
        }}
        self.book.forbid_latin_targets = True

    def test_lowercase_user_entry_reaches_both_glossary_layers(self):
        self.assertEqual(
            [term['source'] for term in self.book.relevant_for_text(
                'The undead moved.'
            )], ['undead']
        )
        self.assertEqual(
            [term['source'] for term in ProofreaderClient._required_glossary(
                'The undead moved.', self.terms
            )], ['undead']
        )

    def test_ordinary_term_matches_any_case_and_proper_name_is_guarded(self):
        for spelling in ('Skystriker', 'skystriker', 'SKYSTRIKER'):
            self.assertEqual(
                [term['source'] for term in self.book.relevant_for_text(
                    '[' + spelling + ']'
                )], ['Skystriker']
            )
            self.assertEqual(
                [term['source'] for term in ProofreaderClient._required_glossary(
                    '[' + spelling + ']', self.terms
                )], ['Skystriker']
            )
        self.assertEqual(self.book.relevant_for_text('a black stone'), [])
        self.assertEqual(
            [term['source'] for term in self.book.relevant_for_text(
                'BLACK spoke.'
            )], ['Black']
        )

    def test_all_caps_hint_is_reading_aid_not_source_replacement(self):
        original = 'THE ORIOLE AND THE ORCHID\nDNA\nThis is prose.\nBALANCE'
        self.assertEqual(_source_case_hints(original), [
            {'source': 'THE ORIOLE AND THE ORCHID',
             'read_as': 'the oriole and the orchid'},
            {'source': 'BALANCE', 'read_as': 'balance'},
        ])
        self.assertIn('THE ORIOLE', original)

    def test_request_payload_contains_both_glossary_and_heading_hint(self):
        settings = {
            'provider': 'local', 'endpoint': 'http://unused.invalid',
            'model': 'test', 'review_mode': 'full',
            'source_language': 'English', 'target_language': 'Ukrainian',
            'prompt': ('Edit {source_language} into {target_language}. '
                       '{book_instructions} {auto_memory_instructions} '
                       '{terminology_instructions}'),
            'auto_repair_suspicious_responses': False,
        }
        client = ProofreaderClient(settings)
        captured = {}

        def fake_request(system_prompt, payload_text):
            captured['system'] = system_prompt
            captured['payload'] = json.loads(payload_text)
            return json.dumps({'items': [{
                'id': 'p1', 'revised': 'Небесний Удар і немертвий.',
                'notes': '', 'severity': 'none', 'alignment': 'ok',
            }]}, ensure_ascii=False)

        client._request_text = fake_request
        client.proofread_many([{
            'id': 'p1',
            'original': 'THE ORIOLE AND THE ORCHID\nSKYSTRIKER and undead',
            'translation': 'Небесний Удар і немертвий.',
        }], terminology=self.terms)
        pair = captured['payload']['pairs'][0]
        self.assertIn('THE ORIOLE AND THE ORCHID', pair['original'])
        self.assertEqual(pair['source_case_hints'][0]['read_as'],
                         'the oriole and the orchid')
        self.assertEqual(
            {term['source'] for term in pair['required_glossary']},
            {'Skystriker', 'undead'},
        )
        self.assertIn('undead', captured['system'])
        self.assertIn('ALL-CAPS SOURCE LINES', captured['system'])


suite = unittest.defaultTestLoader.loadTestsFromTestCase(CaseGlossaryTests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful():
    raise SystemExit(1)
