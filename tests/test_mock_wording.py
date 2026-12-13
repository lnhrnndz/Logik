"""Guard against recurring coaching hints in mock exam instructions.

These checks catch known regressions, not course authenticity; authors must
still compare wording with the original course tasks as the blueprint requires.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MockWordingTests(unittest.TestCase):
    def test_no_personal_warnings_or_solution_hints(self):
        forbidden = (
            'äquivalenzumformung', 'eb-frische', 'offene formeln sind erlaubt',
            'rein syntaktisch äussersten', 'setze die richtige startmenge',
            'entwickle den offenen ast', 'richtzeit:',
            'gleiche teilformeln werden nur einmal gezählt',
            'es wird nicht behauptet, dass jemand',
        )
        for path in sorted((ROOT / 'exams').glob('mock-*.json')):
            exam = json.loads(path.read_text(encoding='utf-8'))
            texts = [('conventions', exam.get('conventions', ''))]
            for question in exam['questions']:
                texts.append((question['id'], '\n'.join(
                    [question['prompt'], *question.get('options', [])])))
            for label, text in texts:
                with self.subTest(exam=path.stem, text=label):
                    for phrase in forbidden:
                        self.assertNotIn(phrase, text.casefold())

    def test_tableau_tasks_still_require_rule_annotations(self):
        tasks = {
            'mock-01': ('al-baum-gegenmodell', 'pl-baum-eb-frische'),
            'mock-02': ('al-baum-beweis',),
        }
        for exam_id, ids in tasks.items():
            exam = json.loads((ROOT / 'exams' / f'{exam_id}.json').read_text(
                encoding='utf-8'))
            questions = {q['id']: q for q in exam['questions']}
            for question_id in ids:
                with self.subTest(exam=exam_id, question=question_id):
                    prompt = questions[question_id]['prompt']
                    self.assertIn('Baumkalkül', prompt)
                    self.assertIn('für jede Zeile', prompt)
                    self.assertIn('welcher Regel', prompt)
                    self.assertNotIn('Negationsregel', prompt)

    def test_tableau_solutions_follow_official_setup_and_cite_rules(self):
        # The exact development order is not prescribed. These checks guard
        # the official setup and sources, not the validity of arbitrary proofs.
        for path in sorted((ROOT / 'exams').glob('mock-*.json')):
            exam = json.loads(path.read_text(encoding='utf-8'))
            for question in exam['questions']:
                if (question['type'] != 'open'
                        or 'F08-tableaux' not in question['task_families']):
                    continue
                with self.subTest(exam=path.stem, question=question['id']):
                    solution = question['solution']
                    self.assertIn('1. ¬(', solution)
                    self.assertIn('(NdF)', solution)
                    self.assertIn('(1, α)', solution)
                    self.assertIn('lectures/lecture-08.pdf Folie 7',
                                  question['source'])
                    self.assertIn('official-solutions/solution-11.pdf S. 6–7',
                                  question['source'])
                    if 'T-pl-tableau' in question['topics']:
                        self.assertIn('lectures/lecture-10.pdf', question['source'])


if __name__ == '__main__':
    unittest.main()
