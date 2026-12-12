"""Coverage/key regressions for transcribed course sheets (no PDFs needed)."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SheetTests(unittest.TestCase):
    def load_sheet(self, number):
        exam = json.loads((ROOT / f'exams/sheet-{number}.json').read_text())
        for q in exam['questions']:
            self.assertIn(f'exercise-{number}.pdf', q['source'])
            self.assertIn(f'solution-{number}.pdf', q['source'])
        return {q['id']: q for q in exam['questions']}

    def test_sheet_10_coverage_and_keys(self):
        questions = self.load_sheet(10)
        expected_ids = (
            [f's10-1-{i}' for i in range(1, 6)]
            + [f's10-2-{letter}' for letter in 'abcd']
            + [f's10-3-{letter}' for letter in 'abcde']
            + [f's10-4-{letter}' for letter in 'abcdefg']
        )
        self.assertEqual(list(questions), expected_ids)
        for i, key in enumerate(([6, 8], [1, 3], [0, 2]), 1):
            q = questions[f's10-1-{i}']
            self.assertEqual(q['type'], 'multiple')
            self.assertEqual(len(q['options']), 12)
            self.assertEqual(q['correct'], key)
        self.assertEqual(questions['s10-1-4']['correct'], [False] * 4)
        self.assertEqual(questions['s10-1-5']['correct'], [False, False, False, True])
        for letter, key in zip('abcdefg', [9, 5, 1, 4, 8, 2, 0]):
            q = questions[f's10-4-{letter}']
            self.assertEqual(q['type'], 'single')
            self.assertEqual(len(q['options']), 11)
            self.assertEqual(q['correct'], [key])
        for part, letters in ((2, 'abcd'), (3, 'abcde')):
            for letter in letters:
                self.assertEqual(questions[f's10-{part}-{letter}']['type'], 'open')

    def test_sheet_11_coverage_and_keys(self):
        questions = self.load_sheet(11)
        expected_ids = (
            [f'11-{i}' for i in range(1, 8)]
            + [f'11-8{letter}' for letter in 'abcd']
            + [f'11-9{letter}' for letter in 'abcd']
            + ['11-10']
            + [f'11-11{letter}' for letter in 'abc']
            + [f'11-12{letter}' for letter in 'abcdefgh']
            + ['11-13', '11-14', '11-15']
        )
        self.assertEqual(list(questions), expected_ids)
        keys = {
            '11-1': [False, False, True, True], '11-2': [False] * 4,
            '11-3': [False, False, True, True], '11-4': [False, False, True, False],
            '11-5': [True, False, True, False], '11-6': [True] * 4,
            '11-9a': [False, True, False, False], '11-9b': [False, False, False, True],
            '11-9c': [False, False, True, False], '11-9d': [False] * 4,
            '11-10': [True, False, False, True], '11-13': [True, True, True, False],
        }
        for key, correct in keys.items():
            self.assertEqual(questions[key]['type'], 'kprim')
            self.assertEqual(questions[key]['correct'], correct)
        for letter, key in zip('abcdefgh', [9, 4, 6, 4, 5, 2, 4, 8]):
            q = questions[f'11-12{letter}']
            self.assertEqual(q['type'], 'single')
            self.assertEqual(len(q['options']), 10)
            self.assertEqual(q['correct'], [key])
        open_questions = [q for q in questions.values() if q['type'] == 'open']
        self.assertEqual(len(open_questions), 10)
        self.assertTrue(all(q.get('solution') for q in open_questions))
        self.assertEqual(sum(q.get('points', 1) for q in questions.values()
                             if q['type'] != 'open'), 50)
        # Each valuation is one statement containing all four equations.
        for letter in 'abcd':
            for option in questions[f'11-9{letter}']['options']:
                self.assertEqual(len(option.splitlines()), 4)


if __name__ == '__main__':
    unittest.main()
