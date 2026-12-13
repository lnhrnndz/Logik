"""Stable exam/question identifiers and blueprint metadata (no local PDFs needed)."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exams = {
            path.stem: json.loads(path.read_text(encoding='utf-8'))
            for path in sorted((ROOT / 'exams').glob('*.json'))
        }
        cls.exams['template'] = json.loads(
            (ROOT / 'examples/template.json').read_text(encoding='utf-8'))
        blueprint = (ROOT / 'docs/exam-blueprint.md').read_text(encoding='utf-8')
        # Read the catalogue, not incidental mentions elsewhere in the document.
        sections = re.finditer(
            r'^### (F\d{2}-[a-z-]+) — [^\n]+\n(.*?)(?=^### |^## |\Z)',
            blueprint, re.MULTILINE | re.DOTALL,
        )
        cls.family_topics = {}
        for section in sections:
            topics_line = re.search(r'^- Themen: (.+)\.$', section[2], re.MULTILINE)
            if topics_line is None:
                raise AssertionError(f'Blueprint family {section[1]} has no topics')
            topics = set(re.findall(r'`(T-[a-z-]+)`', topics_line[1]))
            if not topics or section[1] in cls.family_topics:
                raise AssertionError(f'Invalid blueprint family {section[1]}')
            cls.family_topics[section[1]] = topics
        if not cls.family_topics:
            raise AssertionError('No family/topic catalogue found in the blueprint')

    def test_real_exam_ids_are_stable_and_unique(self):
        expected = {'template': 'template', 'sheet-10': 'sheet-10', 'sheet-11': 'sheet-11'}
        self.assertTrue(expected.keys() <= self.exams.keys())
        ids = []
        for stem, exam in self.exams.items():
            with self.subTest(exam=stem):
                self.assertEqual(exam['id'], expected.get(stem, stem))
                ids.append(exam['id'])
        self.assertEqual(len(ids), len(set(ids)))

    def test_existing_question_ids_remain_stable(self):
        expected = {
            'template': ['tautologie', 'folgerung', 'quantoren', 'gegenbewertung'],
            'sheet-10': (
                [f's10-1-{i}' for i in range(1, 6)]
                + [f's10-2-{letter}' for letter in 'abcd']
                + [f's10-3-{letter}' for letter in 'abcde']
                + [f's10-4-{letter}' for letter in 'abcdefg']
            ),
            'sheet-11': (
                [f'11-{i}' for i in range(1, 8)]
                + [f'11-8{letter}' for letter in 'abcd']
                + [f'11-9{letter}' for letter in 'abcd']
                + ['11-10']
                + [f'11-11{letter}' for letter in 'abc']
                + [f'11-12{letter}' for letter in 'abcdefgh']
                + ['11-13', '11-14', '11-15']
            ),
        }
        for stem, ids in expected.items():
            with self.subTest(exam=stem):
                self.assertEqual([q['id'] for q in self.exams[stem]['questions']], ids)

    def test_every_real_question_has_coherent_blueprint_metadata(self):
        for stem, exam in self.exams.items():
            ids = []
            for question in exam['questions']:
                with self.subTest(exam=stem, question=question.get('id')):
                    self.assertIsInstance(question['id'], str)
                    self.assertTrue(question['id'].strip())
                    ids.append(question['id'])
                    for field in ('task_families', 'topics'):
                        values = question[field]
                        self.assertIsInstance(values, list)
                        self.assertTrue(values)
                        self.assertTrue(all(isinstance(value, str) for value in values))
                        self.assertEqual(len(values), len(set(values)))
                    families = set(question['task_families'])
                    topics = set(question['topics'])
                    self.assertLessEqual(families, self.family_topics.keys())
                    allowed_topics = set().union(*(self.family_topics[f] for f in families))
                    self.assertLessEqual(topics, allowed_topics)
                    # A mixed question must actually cover each declared family.
                    for family in families:
                        self.assertTrue(topics & self.family_topics[family], family)
            self.assertEqual(len(ids), len(set(ids)), stem)

    def test_representative_family_and_topic_mappings(self):
        expected = {
            ('template', 'tautologie'): (
                {'F01-consequence'}, {'T-entailment'}),
            ('template', 'folgerung'): (
                {'F01-consequence', 'F07-arguments'},
                {'T-entailment', 'T-valid-patterns'}),
            ('template', 'quantoren'): (
                {'F01-consequence'}, {'T-equivalence'}),
            ('template', 'gegenbewertung'): (
                {'F07-arguments'}, {'T-fallacies', 'T-counterexample'}),
            ('sheet-10', 's10-1-1'): (
                {'F06-formalization'}, {'T-pl-translation'}),
            ('sheet-10', 's10-1-4'): (
                {'F07-arguments'}, {'T-valid-patterns', 'T-fallacies'}),
            ('sheet-10', 's10-2-d'): (
                {'F06-formalization'},
                {'T-pl-translation', 'T-symbol-interpretation', 'T-quantifier-order'}),
            ('sheet-10', 's10-3-a'): (
                {'F08-tableaux'}, {'T-pl-tableau', 'T-proof-annotation'}),
            ('sheet-10', 's10-4-f'): (
                {'F02-syntax-classification'},
                {'T-wellformedness', 'T-main-operator', 'T-quantifier-scope'}),
            ('sheet-10', 's10-4-g'): (
                {'F02-syntax-classification'},
                {'T-wellformedness', 'T-main-operator', 'T-quantifier-scope'}),
            ('sheet-11', '11-1'): (
                {'F12-puzzles'}, {'T-knights-knaves', 'T-constraint-reasoning'}),
            ('sheet-11', '11-4'): (
                {'F03-subformulas', 'F02-syntax-classification'},
                {'T-subformula', 'T-immediate-subformula', 'T-free-bound'}),
            ('sheet-11', '11-5'): (
                {'F01-consequence', 'F10-relations-sets'},
                {'T-entailment', 'T-consistency', 'T-set-relations'}),
            ('sheet-11', '11-6'): (
                {'F01-consequence', 'F11-language-connectives'},
                {'T-entailment', 'T-equivalence', 'T-meta-object'}),
            ('sheet-11', '11-7'): (
                {'F03-subformulas'}, {'T-subformula', 'T-precedence'}),
            ('sheet-11', '11-8a'): (
                {'F04-polish'}, {'T-prefix-notation', 'T-parsing'}),
            ('sheet-11', '11-9a'): (
                {'F05-valuations'}, {'T-boolean-extension', 'T-truth-functions'}),
            ('sheet-11', '11-11b'): (
                {'F06-formalization'}, {'T-symbol-interpretation'}),
            ('sheet-11', '11-12h'): (
                {'F02-syntax-classification'}, {'T-main-operator', 'T-quantifier-scope'}),
            ('sheet-11', '11-13'): (
                {'F07-arguments'}, {'T-valid-patterns', 'T-fallacies'}),
            ('sheet-11', '11-14'): (
                {'F08-tableaux', 'F10-relations-sets'},
                {'T-pl-tableau', 'T-proof-annotation', 'T-relation-properties'}),
            ('sheet-11', '11-15'): (
                {'F06-formalization', 'F08-tableaux'},
                {'T-pl-translation', 'T-symbol-interpretation', 'T-quantifier-order',
                 'T-pl-tableau', 'T-proof-annotation'}),
        }
        for (stem, question_id), (families, topics) in expected.items():
            with self.subTest(exam=stem, question=question_id):
                question = next(q for q in self.exams[stem]['questions']
                                if q['id'] == question_id)
                self.assertEqual(set(question['task_families']), families)
                self.assertEqual(set(question['topics']), topics)

    def test_formats_are_not_task_families_or_topics(self):
        # Lecture 11 p. 4 distinguishes sc, mc and Kprim; these are formats,
        # not skills. Tutorial 10 p. 19 confirms that negated quantifiers still
        # belong to classification tasks; do not reinterpret their answer keys.
        questions = {
            (stem, q['id']): q
            for stem, exam in self.exams.items() for q in exam['questions']
        }
        for key, question_type in (
            (('sheet-10', 's10-1-1'), 'multiple'),
            (('sheet-10', 's10-1-4'), 'kprim'),
            (('sheet-10', 's10-4-f'), 'single'),
            (('sheet-11', '11-15'), 'open'),
        ):
            with self.subTest(question=key):
                self.assertEqual(questions[key]['type'], question_type)
        for key, category in (
            (('sheet-10', 's10-4-f'), 'Existenzaussage'),
            (('sheet-11', '11-12h'), 'Allaussage'),
        ):
            with self.subTest(question=key):
                question = questions[key]
                self.assertEqual(question['options'][question['correct'][0]], category)
                self.assertEqual(question['task_families'], ['F02-syntax-classification'])


if __name__ == '__main__':
    unittest.main()
