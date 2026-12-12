from html.parser import HTMLParser
import importlib.util
import itertools
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('build', ROOT / 'scripts/build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class RuleParser(HTMLParser):
    """Read the displayed AL rules, including each stacked component."""
    def __init__(self, page):
        super().__init__()
        self.table = None
        self.cell = None
        self.rules = {'alpha': [], 'beta': []}
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.table = dict(attrs).get('id')
        elif tag == 'tr':
            self.row = []
        elif tag == 'td':
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None and data.strip():
            self.cell.append(data.strip())

    def handle_endtag(self, tag):
        if tag == 'td':
            self.row.append(self.cell)
            self.cell = None
        elif tag == 'tr' and self.table in self.rules and self.row:
            self.rules[self.table].append(self.row)
        elif tag == 'table':
            self.table = None


class BaumregelnTests(unittest.TestCase):
    def test_displayed_al_rules_preserve_truth(self):
        page = (ROOT / 'web/baumregeln.html').read_text(encoding='utf-8')
        rules = RuleParser(page).rules
        self.assertEqual([len(rules[k]) for k in ('alpha', 'beta')], [3, 3])
        for a, b in itertools.product((False, True), repeat=2):
            values = {
                'A': a, 'B': b, '¬A': not a, '¬B': not b,
                'A ∧ B': a and b, 'A ∨ B': a or b, 'A → B': not a or b,
                '¬(A ∧ B)': not (a and b), '¬(A ∨ B)': not (a or b),
                '¬(A → B)': not (not a or b),
            }
            for kind, rows in rules.items():
                for row in rows:
                    with self.subTest(kind=kind, rule=row, a=a, b=b):
                        source = values[row[0][0]]
                        components = [values[text] for cell in row[1:] for text in cell]
                        self.assertEqual(len(components), 2)
                        self.assertEqual(source, (all if kind == 'alpha' else any)(components))

    def test_build_publishes_standalone_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            builder.build(ROOT / 'exams', output)
            reference = output / 'baumregeln.html'
            page = reference.read_text(encoding='utf-8')
            self.assertEqual(page, (ROOT / 'web/baumregeln.html').read_text(encoding='utf-8'))
            self.assertIn('href="baumregeln.html"', (output / 'index.html').read_text())
            for text in ('lang="de"', 'href="index.html"', '@media print',
                         'break-before: page', 'AB · Allbeseitigung',
                         'EB · Existenzbeseitigung', '¬∀x A', '¬∃x A',
                         'a neu auf dem Ast', '× 5 / 8L', '× 7 / 8R'):
                self.assertIn(text, page)
            for external in ('<script', '<link ', 'src=', 'href="http'):
                self.assertNotIn(external, page)

    def test_reference_slug_collision_fails_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input'
            source.mkdir()
            (source / 'baumregeln.json').write_text(
                (ROOT / 'exams/template.json').read_text())
            output = Path(directory) / 'output'
            with self.assertRaisesRegex(ValueError, 'reserved'):
                builder.build(source, output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
