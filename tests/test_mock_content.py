"""Semantic regression checks for the published mocks."""
import itertools
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BINARY = {'∧': 'K', '∨': 'A', '→': 'M', '↔': 'B'}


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


def parse_formula(text):
    """Parse AL using the course precedence, without assuming associativity."""
    tokens = re.findall(r'[a-z]|[¬∧∨→↔()]', text)
    position = 0

    def parse(level=0):
        nonlocal position
        if level < 4:
            operator = ('↔', '→', '∨', '∧')[level]
            left = parse(level + 1)
            if position < len(tokens) and tokens[position] == operator:
                position += 1
                return (operator, left, parse(level + 1))
            return left
        token = tokens[position]
        position += 1
        if token == '¬':
            return ('¬', parse(4))
        if token == '(':
            result = parse()
            assert tokens[position] == ')'
            position += 1
            return result
        assert token.islower()
        return token

    result = parse()
    assert position == len(tokens), (text, tokens[position:])
    return result


def prefix(tree):
    if isinstance(tree, str):
        return tree
    return ('N' if tree[0] == '¬' else BINARY[tree[0]]) + ''.join(
        prefix(child) for child in tree[1:])


def subformulas(tree):
    result = {tree}
    if isinstance(tree, tuple):
        for child in tree[1:]:
            result.update(subformulas(child))
    return result


class MockNotationTests(unittest.TestCase):
    def test_mock_exams_use_course_consequence_notation(self):
        for path in sorted((ROOT / 'exams').glob('mock-*.json')):
            with self.subTest(exam=path.name):
                text = path.read_text(encoding='utf-8')
                exam = json.loads(text)
                self.assertNotIn('⊨', json.dumps(exam, ensure_ascii=False))


class Mock01Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-01.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}
        cls.valuations = list(itertools.product((False, True), repeat=2))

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


class Mock02Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-02.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}
        cls.pairs = list(itertools.product((False, True), repeat=2))
        cls.triples = list(itertools.product((False, True), repeat=3))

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


class Mock03Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-03.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}
        cls.valuations = list(itertools.product((False, True), repeat=2))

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
        question = self.questions['praefix-schreiben']
        formula = re.search(r'die Formel (.+?) in polnischer Notation', question['prompt'])[1]
        self.assertIn(prefix(parse_formula(formula)),
                      re.findall(r'\b[NKAMB][NKAMBp-z]+\b', question['solution']))



class Mock04Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-04.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}

    def test_full_sheet_structure_and_scoring(self):
        sheet = json.loads((ROOT / 'exams/sheet-11.json').read_text(encoding='utf-8'))
        self.assertEqual(self.exam['duration_minutes'], 90)
        self.assertEqual(
            [(q['id'].removeprefix('04-'), q['type']) for q in self.exam['questions']],
            [(q['id'].removeprefix('11-'), q['type']) for q in sheet['questions']],
        )
        self.assertEqual(sum(q.get('points', 0) for q in self.questions.values()), 50)
        written = [q for q in self.questions.values() if q['type'] == 'open']
        self.assertEqual(len(written), 10)
        self.assertEqual(sum(int(re.search(r'\((\d+) schriftliche', q['prompt'])[1])
                             for q in written), 50)

    def test_knights_and_knaves_by_exhaustion(self):
        # C iff (not D and true arithmetic).
        models = [(c, d) for c, d in itertools.product((False, True), repeat=2)
                  if c == (not d and 8 + 4 == 12)]
        actual = [all(not c or not d for c, d in models),
                  all(c for c, d in models),
                  all(c or d for c, d in models),
                  any(not c and not d for c, d in models)]
        self.assertEqual(self.questions['04-1']['correct'], actual)

    def test_subformula_count_and_prefix_keys(self):
        question = self.questions['04-7']
        tree = parse_formula(question['prompt'].splitlines()[-1])
        answer = re.search(r'\d+', question['solution'])
        self.assertIsNotNone(answer)
        self.assertEqual(int(answer[0]), len(subformulas(tree)))
        for letter in 'abcd':
            q = self.questions[f'04-8{letter}']
            tree = parse_formula(q['prompt'].splitlines()[-1])
            self.assertEqual(prefix(tree), q['solution'].splitlines()[0])

    def test_all_sixteen_extension_options(self):
        possible = {(not (p or q), p and q, not p or q, p == q)
                    for p, q in itertools.product((False, True), repeat=2)}
        seen = set()
        for letter in 'abcd':
            question = self.questions[f'04-9{letter}']
            vectors = [tuple(value == 'w' for value in re.findall(r'= ([wf])', option))
                       for option in question['options']]
            self.assertTrue(all(len(vector) == 4 for vector in vectors))
            self.assertEqual(question['correct'], [v in possible for v in vectors])
            seen.update(vectors)
        self.assertEqual(seen, set(itertools.product((False, True), repeat=4)))


class Mock05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exam = json.loads((ROOT / 'exams/mock-05.json').read_text(encoding='utf-8'))
        cls.questions = {q['id']: q for q in cls.exam['questions']}

    def test_written_prefix_translations(self):
        question = self.questions['praefix-uebersetzen']
        for letter in 'ab':
            formula = re.search(rf'\({letter}\) (.+)', question['prompt'])[1]
            answer = re.search(rf'\({letter}\) ([NKAMBpqr]+)\.', question['solution'])[1]
            self.assertEqual(prefix(parse_formula(formula)), answer)

    def test_course_selection_formats_and_keys(self):
        # Regression: course selection tasks must not become additional
        # written diagnostic explanations in this short mock.
        self.assertEqual(self.exam['duration_minutes'], 30)
        self.assertEqual(sum(q['type'] == 'open' for q in self.questions.values()), 4)
        for question_id in ('wahrheit-folgerung', 'schlussbeurteilungen',
                            'bewertungen-erweitern'):
            self.assertEqual(self.questions[question_id]['type'], 'kprim')
        self.assertNotIn('gegenbeispiel-wahre-konklusion', self.questions)
        self.assertNotIn('bewertungen-begruenden', self.questions)
        possible = {(not (p or q), p and q, implies(p, q), p == q)
                    for p, q in itertools.product((False, True), repeat=2)}
        question = self.questions['bewertungen-erweitern']
        vectors = [tuple(value == 'w' for value in re.findall(r'= ([wf])', option))
                   for option in question['options']]
        self.assertTrue(all(len(vector) == 4 for vector in vectors))
        self.assertEqual(question['correct'], [v in possible for v in vectors])
        pairs = list(itertools.product((False, True), repeat=2))
        cases = [
            (lambda p, q: implies(p, q) and not q, lambda p, q: not p),
            (lambda p, q: implies(p, q) and not p, lambda p, q: not q),
            (lambda p, q: implies(p, q) and p, lambda p, q: q),
            (lambda p, q: implies(p, q) and q, lambda p, q: p),
        ]
        self.assertEqual(self.questions['schlussbeurteilungen']['correct'],
                         [all(implies(prem(p, q), conclusion(p, q)) for p, q in pairs)
                          for prem, conclusion in cases])

    def test_interpretations_preserve_the_conjunction(self):
        # Unlike the original sheet's disjunction, this mock requires BOTH
        # achievements. Its countercase must negate at least one achievement.
        question = self.questions['symbolinterpretationen']
        self.assertIn('einen Aufsatz verfasst und einen Vortrag hält', question['prompt'])
        self.assertIn('keinen Aufsatz oder x hält keinen Vortrag', question['solution'])
        self.assertIn('kein Teilnehmer des Seminars ORION oder', question['solution'])
        for participant, essay, talk in itertools.product((False, True), repeat=3):
            countercase = not essay or not talk
            target = implies(participant, essay and talk)
            self.assertEqual(not (participant and countercase), target)
            self.assertEqual(not participant or (essay and talk), target)

    def test_relational_consequence_on_all_three_element_relations(self):
        # Exhaustive small-model check supplements, not replaces, the
        # source-checked annotated proof. Both premises matter.
        domain = range(3)
        pairs = list(itertools.product(domain, repeat=2))
        missing_symmetry = missing_transitivity = False
        for bits in itertools.product((False, True), repeat=len(pairs)):
            relation = {pair for pair, present in zip(pairs, bits) if present}
            symmetric = all((y, x) in relation for x, y in relation)
            transitive = all((x, z) in relation for x, y in relation
                             for v, z in relation if y == v)
            conclusion = all((x, x) in relation for x, y in relation)
            if symmetric and transitive:
                self.assertTrue(conclusion)
            missing_symmetry |= transitive and not conclusion
            missing_transitivity |= symmetric and not conclusion
        self.assertTrue(missing_symmetry)
        self.assertTrue(missing_transitivity)
        proof = self.questions['relationsbaum']['solution']
        for instance in [
            '∀y∀z((Pay ∧ Pyz) → Paz) (5, AB mit a)',
            '∀z((Pab ∧ Pbz) → Paz) (13, AB mit b)',
            '(Pab ∧ Pba) → Paa (14, AB mit a)',
        ]:
            self.assertIn(instance, proof)


if __name__ == '__main__':
    unittest.main()
