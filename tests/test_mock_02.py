"""Independent truth-functional and structural checks for the AL-only mock."""
import itertools
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def implies(p, q):
    return not p or q


def parse_prefix(text):
    """Return a syntax tree, rejecting missing or surplus arguments."""
    tokens = iter(text)

    def parse():
        token = next(tokens)
        if token == 'N':
            return (token, parse())
        if token in 'KAM':
            return (token, parse(), parse())
        if token in 'pqr':
            return token
        raise ValueError(token)

    tree = parse()
    if next(tokens, None) is not None:
        raise ValueError('Surplus arguments')
    return tree


class Mock02Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-02.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}
        cls.pairs = list(itertools.product((False, True), repeat=2))
        cls.triples = list(itertools.product((False, True), repeat=3))

    def test_scope_scoring_and_solutions(self):
        self.assertEqual(self.exam['duration_minutes'], 30)
        self.assertEqual(len(self.questions), 12)
        automatic = [q for q in self.questions.values() if q['type'] != 'open']
        self.assertEqual(len(automatic), 9)
        self.assertEqual(sum(q['points'] for q in automatic), 18)
        forbidden = {'T-pl-translation', 'T-pl-tableau', 'T-quantifier-order',
                     'T-quantifier-scope', 'T-free-bound'}
        for q in self.questions.values():
            with self.subTest(question=q['id']):
                self.assertFalse(forbidden & set(q['topics']))
                self.assertNotIn('∀', json.dumps(q, ensure_ascii=False))
                self.assertNotIn('∃', json.dumps(q, ensure_ascii=False))
                self.assertTrue(q['source'].strip())
                self.assertTrue(q['solution'].strip())
                if q['type'] == 'open':
                    self.assertFalse({'points', 'correct', 'options'} & q.keys())

    def test_consequence_and_consistency_for_all_formula_sets(self):
        # Each two-atom formula is represented by its truth set. All subsets
        # of the four valuations occur, covering all semantic premise sets.
        universe = set(range(4))
        truth_sets = [set(i for i, bit in enumerate(bits) if bit)
                      for bits in itertools.product((False, True), repeat=4)]
        p_set = {i for i, (p, q) in enumerate(self.pairs) if p}
        q_set = {i for i, (p, q) in enumerate(self.pairs) if q}
        actual = [
            all(bool(gamma & (universe - p_set))
                for gamma in truth_sets if gamma and gamma <= p_set),
            all(gamma <= universe for gamma in truth_sets),
            all(gamma & q_set <= p_set for gamma in truth_sets if gamma <= p_set),
            all(bool(weaker) for gamma in truth_sets for weaker in truth_sets
                if gamma and gamma <= weaker),
        ]
        self.assertEqual(self.questions['folgerung-grundlagen']['correct'], actual)

    def test_subformulas_from_syntax_tree(self):
        conjunction = ('∧', 'p', 'q')
        formula = ('↔', conjunction, ('¬', conjunction))

        def subformulas(tree):
            found = {tree}
            if isinstance(tree, tuple):
                for child in tree[1:]:
                    found |= subformulas(child)
            return found

        parts = subformulas(formula)
        actual = [len(parts) == 5, formula[1:] == ('p', 'q'),
                  ('¬', conjunction) in parts, ('¬', 'p') in parts]
        self.assertEqual(self.questions['teilformeln-zaehlen']['correct'],
                         [i for i, value in enumerate(actual) if value])

    def test_polish_key_by_parsing_each_option(self):
        question = self.questions['polnisch-uebersetzen']
        target = ('A', ('N', ('M', 'p', 'q')), ('K', 'r', 'p'))
        self.assertEqual(question['correct'],
                         [i for i, text in enumerate(question['options'])
                          if parse_prefix(text) == target])

    def test_boolean_extension_by_exhaustion(self):
        cases = [lambda p, q: (p == q) and not (p or q),
                 lambda p, q: not implies(p, q) and q,
                 lambda p, q: p and q and implies(p, q),
                 lambda p, q: not (p or q) and p and q]
        self.assertEqual(self.questions['bewertung-erweitern']['correct'],
                         [any(case(p, q) for p, q in self.pairs) for case in cases])

    def test_equivalence_and_only_if_keys(self):
        for question_id, target, options in [
            ('aequivalenz', lambda p, q: not implies(p, q),
             [lambda p, q: p and not q, lambda p, q: not p or q,
              lambda p, q: not (not p or q), lambda p, q: implies(q, p)]),
            ('nur-wenn-al', implies,
             [lambda p, q: implies(q, p), implies,
              lambda p, q: implies(not q, not p), lambda p, q: p == q]),
        ]:
            with self.subTest(question=question_id):
                correct = [i for i, option in enumerate(options)
                           if all(option(p, q) == target(p, q) for p, q in self.pairs)]
                self.assertEqual(self.questions[question_id]['correct'], correct)

    def test_argument_keys_by_exhaustion(self):
        cases = [
            (lambda p, q, r: (p or q) and not p, lambda p, q, r: q),
            (lambda p, q, r: implies(p, q) and q, lambda p, q, r: p),
            (lambda p, q, r: implies(p, q) and implies(q, r),
             lambda p, q, r: implies(p, r)),
            (lambda p, q, r: (p or q) and p, lambda p, q, r: not q),
        ]
        self.assertEqual(self.questions['schlussformen']['correct'],
                         [all(not prem(*v) or conclusion(*v) for v in self.triples)
                          for prem, conclusion in cases])

    def test_knights_puzzle_by_exhaustion(self):
        models = [(a, b) for a, b in self.pairs if a == ((not a) or b)]
        self.assertEqual(models, [(True, True)])
        actual = [all(not a for a, b in models), all(b for a, b in models),
                  all(a != b for a, b in models), len(models) == 1]
        self.assertEqual(self.questions['ritter-schurken']['correct'], actual)

    def test_written_countervaluation(self):
        p, q, r = False, False, True
        self.assertTrue(implies(p, q) and implies(q, r) and r)
        self.assertFalse(p)

    def test_written_truth_table(self):
        rows = []
        for p, q in itertools.product((True, False), repeat=2):
            a = (p or q) and not (p and q)
            b = not (p == q)
            rows.append(a)
            self.assertEqual(a, b)
            row = [p, q, p or q, p and q, not (p and q), a, p == q, b]
            text = ' | '.join('w' if value else 'f' for value in row)
            self.assertIn(text, self.questions['wahrheitstabelle-xor']['solution'])
        self.assertEqual(set(rows), {False, True})

    def test_written_tableau_entailment(self):
        self.assertTrue(all(not ((p or q) and implies(p, r) and implies(q, r)) or r
                            for p, q, r in self.triples))
        # The four documented terminal branches each have a literal clash.
        for branch in ({'p', '¬p', '¬r'}, {'p', 'r', '¬r'},
                       {'q', '¬q', '¬r'}, {'q', 'r', '¬r'}):
            self.assertTrue(any(atom in branch and '¬' + atom in branch
                                for atom in ('p', 'q', 'r')))


if __name__ == '__main__':
    unittest.main()
