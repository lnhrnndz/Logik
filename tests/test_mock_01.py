"""Independent semantic checks for the newly authored short mock."""
import itertools
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def implies(p, q):
    return not p or q


class Mock01Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-01.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}
        cls.valuations = list(itertools.product((False, True), repeat=2))

    def test_short_mock_scoring_and_solutions(self):
        self.assertEqual(len(self.questions), 12)
        automatic = [q for q in self.questions.values() if q['type'] != 'open']
        written = [q for q in self.questions.values() if q['type'] == 'open']
        self.assertEqual(len(automatic), 9)
        self.assertEqual(sum(q['points'] for q in automatic), 18)
        self.assertEqual(len(written), 3)
        for q in self.questions.values():
            self.assertTrue(q['solution'].strip())
            self.assertTrue(q['source'].strip())
        for q in written:
            self.assertFalse({'points', 'correct', 'options'} & q.keys())

    def test_mock_exams_use_course_consequence_notation(self):
        for path in sorted((ROOT / 'exams').glob('mock-*.json')):
            with self.subTest(exam=path.name):
                text = path.read_text(encoding='utf-8')
                exam = json.loads(text)
                self.assertNotIn('⊨', json.dumps(exam, ensure_ascii=False))
                self.assertTrue(any('⇒' in option
                                    for q in exam['questions']
                                    for option in q.get('options', [])))

    def test_consequence_key_by_exhaustion(self):
        cases = [
            (lambda p, q: p and not p, lambda p, q: q),
            (lambda p, q: implies(p, q) and not q, lambda p, q: not p),
            (lambda p, q: implies(p, q) and not p, lambda p, q: not q),
        ]
        valid = [all(not premises(p, q) or conclusion(p, q)
                     for p, q in self.valuations)
                 for premises, conclusion in cases]
        # The second option is refuted by the inconsistent first premise set.
        self.assertEqual(self.questions['folgerung-konsistenz']['correct'],
                         [valid[0], False, valid[1], valid[2]])

    def test_extension_key_by_exhaustion(self):
        cases = [
            lambda p, q: (p or q) and not implies(p, q),
            lambda p, q: (p and q) and not (p == q),
            lambda p, q: implies(p, q) and not implies(q, p),
            lambda p, q: not p and not (p or q),
        ]
        actual = [any(case(p, q) for p, q in self.valuations) for case in cases]
        self.assertEqual(self.questions['boolesche-erweiterbarkeit']['correct'], actual)

    def test_only_translation_on_all_one_person_states(self):
        # Universal sentences of these pointwise forms are equivalent exactly
        # when their one-person truth conditions agree.
        target = [implies(z, l) for l, z in self.valuations]
        options = [
            lambda l, z: implies(z, l),
            lambda l, z: implies(l, z),
            lambda l, z: not (z and not l),
            lambda l, z: z == l,
        ]
        correct = [i for i, option in enumerate(options)
                   if [option(l, z) for l, z in self.valuations] == target]
        self.assertEqual(self.questions['nur-formalisieren']['correct'], correct)

    def test_written_quantifier_countermodel(self):
        domain = (0, 1)
        helps = {(0, 1), (1, 0)}
        every_student_gets_help = all(any((y, x) in helps for y in domain)
                                      for x in domain)
        one_person_helps_all = any(all((y, x) in helps for x in domain)
                                   for y in domain)
        self.assertTrue(every_student_gets_help)
        self.assertFalse(one_person_helps_all)

    def test_pl_tableau_uses_direct_course_rules(self):
        # Regression: AB applies directly to the negated existential; the
        # former solution rewrote it as a universal and invented a rule label.
        solution = self.questions['pl-baum-eb-frische']['solution']
        for step in (
            '3. ¬∃x ¬Px (1, α)',
            '8. ¬Qa (5, EB; a neu auf dem Ast)',
            '9. ¬¬Pa (3, AB mit a)',
            '10. Pa (9, α)',
            '11. Pa → Qa (6, AB mit a)',
            '12L. ¬Pa (11, β), geschlossen durch 10/12L.',
            '12R. Qa (11, β), geschlossen durch 8/12R.',
        ):
            self.assertIn(step, solution)
        self.assertNotIn('∀x ¬¬Px', solution)
        self.assertNotIn('Negation einer Existenzformel', solution)
        self.assertNotIn('(8, Doppelnegation)', solution)

    def test_pl_tableau_entailment_in_small_models(self):
        # A finite-model regression check, not a substitute for the proof.
        for size in (1, 2, 3):
            domain = set(range(size))
            subsets = [set(x for x, present in enumerate(bits) if present)
                       for bits in itertools.product((False, True), repeat=size)]
            for p, q in itertools.product(subsets, repeat=2):
                premises = p <= q and bool(p) and bool(domain - q)
                if premises:
                    self.assertTrue(domain - p)


if __name__ == '__main__':
    unittest.main()
