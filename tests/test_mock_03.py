"""Content checks for the 20-minute mock; no private sources required."""
import itertools
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def implies(p, q):
    return not p or q


class Mock03Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-03.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}
        cls.valuations = list(itertools.product((False, True), repeat=2))

    def test_duration_scoring_and_sources(self):
        self.assertEqual(self.exam['id'], 'mock-03')
        self.assertEqual(self.exam['duration_minutes'], 20)
        self.assertEqual(len(self.questions), 8)
        automatic = [q for q in self.questions.values() if q['type'] != 'open']
        written = [q for q in self.questions.values() if q['type'] == 'open']
        self.assertEqual(len(automatic), 5)
        self.assertEqual(sum(q['points'] for q in automatic), 10)
        self.assertEqual(len(written), 3)
        for q in self.questions.values():
            self.assertTrue(q['solution'].strip())
            self.assertIn('official-solutions/', q['source'])
            self.assertIn('exercises/', q['source'])
        for q in written:
            self.assertFalse({'correct', 'points', 'options'} & q.keys())

    def test_extension_key_by_exhaustion(self):
        conditions = [
            lambda p, q: not implies(p, q) and not (p or q),
            lambda p, q: (p != q) and not (p and q),
            lambda p, q: not (p or q) and implies(p, q),
            lambda p, q: not (p and q) and not (p or q) and (p != q),
        ]
        actual = [any(case(p, q) for p, q in self.valuations)
                  for case in conditions]
        self.assertEqual(self.questions['gemeinsame-bewertung']['correct'], actual)

    def test_consequence_counterexamples(self):
        # A = p ∨ q, B = p: B implies A but not conversely.
        forward = all(implies(p, p or q) for p, q in self.valuations)
        backward = all(implies(p or q, p) for p, q in self.valuations)
        inconsistent = [(p, q) for p, q in self.valuations if q and not q]
        self.assertTrue(forward)
        self.assertFalse(backward)
        self.assertEqual(inconsistent, [])
        self.assertEqual(self.questions['folgerung-und-erfuellbarkeit']['correct'],
                         [True, True, backward, bool(inconsistent)])

    def test_polish_notation_roundtrip(self):
        tokens = iter('AMpNqKrp')

        def parse():
            token = next(tokens)
            if token == 'N':
                return f'¬{parse()}'
            if token in 'AKM':
                left, right = parse(), parse()
                operator = {'A': '∨', 'K': '∧', 'M': '→'}[token]
                return f'({left} {operator} {right})'
            return token

        self.assertEqual(parse(), '((p → ¬q) ∨ (r ∧ p))')
        self.assertIsNone(next(tokens, None))
        self.assertTrue(self.questions['praefix-schreiben']['solution'].startswith(
            'AMpNqKrp.'))

    def test_pl_consequence_in_small_models(self):
        # Finite enumeration supplements, but does not replace, the course proof.
        for size in (1, 2, 3):
            domain = range(size)
            for values in itertools.product((False, True), repeat=2 * size):
                p, q = values[:size], values[size:]
                premises = (all(implies(p[x], q[x]) for x in domain)
                            and not any(not p[x] for x in domain))
                conclusion = all(q[x] for x in domain)
                self.assertTrue(implies(premises, conclusion))

    def test_tableau_annotations_and_direct_rules(self):
        question = self.questions['pl-folgerungsbaum']
        for text in ('für jede Zeile', 'welcher Regel'):
            self.assertIn(text, question['prompt'])
        for text in ('¬Qa (3, EB;', '¬¬Pa (5, AB mit a)', 'Pa (7, α)',
                     'geschlossen durch 8/10L', 'geschlossen durch 6/10R'):
            self.assertIn(text, question['solution'])


if __name__ == '__main__':
    unittest.main()
