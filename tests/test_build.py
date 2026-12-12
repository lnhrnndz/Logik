import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('build', ROOT / 'scripts/build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.exam = json.loads((ROOT / 'exams/template.json').read_text())
        # Legacy choice fixture; real template exercises default to Kprim.
        self.exam['questions'][0]['type'] = 'single'
        self.exam['questions'][0]['correct'] = [1]

    def test_all_exams_validate(self):
        for path in (ROOT / 'exams').glob('*.json'):
            builder.validate(json.loads(path.read_text()))

    def test_standalone_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            builder.build(ROOT / 'exams', output)
            page = (output / 'template.html').read_text()
            self.assertIn('Logik I · Template', page)
            self.assertIn('function scoreQuestion', page)
            self.assertNotIn('@@', page)
            self.assertNotIn('<script src=', page)
            self.assertNotIn('<link ', page)
            self.assertIn('template.html', (output / 'index.html').read_text())
            self.assertFalse(list(output.rglob('*.pdf')))

    def test_form_controls_do_not_shadow_form_methods(self):
        import re
        page = builder.render(self.exam)
        controls = re.findall(r'<(?:button|input|textarea)\b[^>]*>', page)
        for control in controls:
            self.assertNotRegex(control, r'(?:id|name)=[\"\'](?:reset|submit)[\"\']')

    def test_data_cannot_escape_script(self):
        payload = '</script><script>alert("x")</script>&@@SCRIPT@@'
        self.exam['questions'][0]['prompt'] = payload
        self.exam['title'] = '<b>Example</b>'
        page = builder.render(self.exam)
        self.assertNotIn(payload, page)
        self.assertIn('<title>&lt;b&gt;Example&lt;/b&gt;</title>', page)
        data = page.split('<script id="exam-data" type="application/json">')[1].split('</script>')[0]
        self.assertEqual(json.loads(data)['questions'][0]['prompt'], payload)

    def test_bad_questions_rejected(self):
        bad_values = [
            ('correct', []), ('correct', [99]), ('correct', [True]),
            ('correct', [1, 1]), ('correct', [0, 1]), ('type', 'unknown'),
            ('points', -1), ('points', True), ('points', float('nan')),
            ('points', float('inf')), ('options', ['same', 'same']),
            ('solution', 3), ('prompt', ''),
        ]
        for field, value in bad_values:
            with self.subTest(field=field, value=value):
                exam = copy.deepcopy(self.exam)
                exam['questions'][0][field] = value
                with self.assertRaises(ValueError):
                    builder.validate(exam)

    def test_kprim_is_default_and_accepts_all_false(self):
        q = self.exam['questions'][0]
        del q['type']
        q['correct'] = [False] * 4
        builder.validate(self.exam)
        q['type'] = 'kprim'
        q['correct'] = [True] * 4
        builder.validate(self.exam)

    def test_invalid_kprim_rejected(self):
        q = self.exam['questions'][0]
        q['type'] = 'kprim'
        for key in ([0, 1, 2, 3], [True] * 3, [True, False, None, True], []):
            q['correct'] = key
            with self.assertRaises(ValueError):
                builder.validate(self.exam)
        q['correct'] = [True] * 4
        q['options'] = ['A', 'B', 'C']
        with self.assertRaises(ValueError):
            builder.validate(self.exam)

    def test_duplicate_ids_rejected(self):
        self.exam['questions'][1]['id'] = self.exam['questions'][0]['id']
        with self.assertRaises(ValueError):
            builder.validate(self.exam)

    def test_open_solution_optional(self):
        self.exam['questions'] = [{'id': 'open', 'type': 'open', 'prompt': 'Why?'}]
        builder.render(self.exam)
        self.exam['questions'][0]['points'] = 1
        with self.assertRaises(ValueError):
            builder.validate(self.exam)

    def test_empty_input_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with self.assertRaises(ValueError):
                builder.build(path, path / 'output')


if __name__ == '__main__':
    unittest.main()
