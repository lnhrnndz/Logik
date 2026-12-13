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
        self.rules = {kind: [] for kind in ('alpha', 'beta', 'gamma', 'delta', 'quantifiers')}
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
        self.assertEqual([len(rules[k]) for k in ('alpha', 'beta')], [4, 5])
        for a, b in itertools.product((False, True), repeat=2):
            values = {
                'Y': a, 'Z': b, '¬Y': not a, '¬Z': not b,
                'Y ∧ Z': a and b, 'Y ∨ Z': a or b, 'Y → Z': not a or b,
                '¬(Y ∧ Z)': not (a and b), '¬(Y ∨ Z)': not (a or b),
                '¬(Y → Z)': not (not a or b), '¬¬Y': a,
                'Y ↔ Z': a == b, '¬(Y ↔ Z)': a != b,
            }
            for kind in ('alpha', 'beta'):
                for row in rules[kind]:
                    with self.subTest(kind=kind, rule=row, a=a, b=b):
                        source = values[row[0][0]]
                        branches = [all(values[text] for text in cell) for cell in row[1:]]
                        self.assertEqual(len(branches), 2)
                        self.assertEqual(source, (all if kind == 'alpha' else any)(branches))

    def test_displayed_rules_match_slide_tables(self):
        page = (ROOT / 'web/baumregeln.html').read_text(encoding='utf-8')
        self.assertEqual(RuleParser(page).rules, {
            'alpha': [
                [['Y ∧ Z'], ['Y'], ['Z']],
                [['¬(Y ∨ Z)'], ['¬Y'], ['¬Z']],
                [['¬(Y → Z)'], ['Y'], ['¬Z']],
                [['¬¬Y'], ['Y'], ['Y']],
            ],
            'beta': [
                [['¬(Y ∧ Z)'], ['¬Y'], ['¬Z']],
                [['Y ∨ Z'], ['Y'], ['Z']],
                [['Y → Z'], ['¬Y'], ['Z']],
                [['Y ↔ Z'], ['Y', 'Z'], ['¬Y', '¬Z']],
                [['¬(Y ↔ Z)'], ['¬Y', 'Z'], ['Y', '¬Z']],
            ],
            'quantifiers': [
                [['AB'], ['∀x Px'], ['Pa'], ['a beliebig']],
                [['AB'], ['¬∃x Px'], ['¬Pa'], ['a beliebig']],
                [['EB'], ['∃x Px'], ['Pb'], ['b auf diesem Ast neu']],
                [['EB'], ['¬∀x Px'], ['¬Pb'], ['b auf diesem Ast neu']],
            ],
            'gamma': [
                [['∀x Φ'], ['Φ[a/x]']],
                [['¬∃x Φ'], ['¬Φ[a/x]']],
            ],
            'delta': [
                [['∃x Φ'], ['Φ[a/x]']],
                [['¬∀x Φ'], ['¬Φ[a/x]']],
            ],
        })

    def test_build_publishes_standalone_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            builder.build(ROOT / 'exams', output)
            reference = output / 'baumregeln.html'
            page = reference.read_text(encoding='utf-8')
            self.assertEqual(page, (ROOT / 'web/baumregeln.html').read_text(encoding='utf-8'))
            self.assertIn('href="baumregeln.html"', (output / 'index.html').read_text())
            for text in ('lang="de"', 'href="index.html"', '@media print',
                         'AB (Allbeseitigung)', 'EB (Existenzbeseitigung)',
                         'Vorlesung 08, Folie 7', 'Vorlesung 10, Folie 4',
                         'Wiederholbar.', 'frei wählbar', 'nur einmal',
                         'auf diesem Ast neu'):
                self.assertIn(text, page)
            for external in ('<script', '<link ', 'src=', 'href="http'):
                self.assertNotIn(external, page)

    def test_simple_reference_precedes_muted_formal_rules(self):
        page = (ROOT / 'web/baumregeln.html').read_text(encoding='utf-8')
        simple = page.index('id="quantifiers"')
        formal = page.index('<div class="formal"')
        self.assertLess(simple, formal)
        self.assertLess(formal, page.index('id="gamma"'))
        self.assertLess(formal, page.index('Einsetzungsnotation:'))
        self.assertIn('.formal { color: #666; background: #eee;', page)
        self.assertIn('.formal { break-before: page;', page)
        self.assertIn('print-color-adjust: exact;', page)
        self.assertLess(page.index('<p><strong>Astschluss:'), formal)
        self.assertLess(page.index('</section>', page.index('id="quantifiers"')), formal)
        self.assertIn('∀x(Px → Qx)', page)
        self.assertIn('Pa → Qa', page)

    def test_reference_slug_collision_fails_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input'
            source.mkdir()
            (source / 'baumregeln.json').write_text(
                (ROOT / 'examples/template.json').read_text())
            output = Path(directory) / 'output'
            with self.assertRaisesRegex(ValueError, 'reserved'):
                builder.build(source, output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
