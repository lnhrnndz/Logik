import copy
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('build', ROOT / 'scripts/build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class LinkParser(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.links = []
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.links.append(dict(attrs)['href'])


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.exam = json.loads((ROOT / 'examples/template.json').read_text())
        # Legacy choice fixture; real template exercises default to Kprim.
        self.exam['questions'][0]['type'] = 'single'
        self.exam['questions'][0]['correct'] = [1]

    def test_export_help_has_ai_walkthrough_and_privacy_guidance(self):
        page = builder.render(self.exam)
        export = page.index('id="download-results"')
        trigger = page.index('popovertarget="export-help"', export)
        restart = page.index('id="restart"', export)
        self.assertLess(trigger, restart)
        self.assertIn('>Mit KI durchgehen</button>', page[export:restart])
        toolbar_end = page.index('</div>', restart)
        help_start = page.index('<aside id="export-help"', toolbar_end)
        help_text = page[help_start:page.index('</aside>', help_start)]
        self.assertIn('popover aria-labelledby="export-help-title"', help_text)
        self.assertIn('popovertargetaction="hide" autofocus', help_text)
        self.assertNotIn('<details class="export-help">', page)
        self.assertIn('JSON-Datei', help_text)
        self.assertIn('HTML-Datei', help_text)
        self.assertIn('nicht die Aufgabentexte und Lösungsschlüssel', help_text)
        self.assertIn('Warte dann auf meine Fragen', help_text)
        self.assertIn('id="copy-export-prompt"', help_text)
        self.assertIn('id="export-help-prompt"', help_text)
        self.assertIn('id="copy-export-prompt-status"', help_text)
        self.assertIn('rows="8" readonly hidden', help_text)
        self.assertIn('nach jeder Teilaufgabe an', help_text)
        self.assertIn('Vorab- oder Nachher-Notiz', help_text)
        self.assertIn('persönlichen Antworten und Notizen', help_text)
        self.assertIn('nichts automatisch an eine KI gesendet', help_text)

    def test_all_exams_validate(self):
        for path in (ROOT / 'exams').glob('*.json'):
            builder.validate(json.loads(path.read_text()))

    def test_standalone_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            builder.build(ROOT / 'exams', output)
            page = (output / 'mock-01.html').read_text()
            self.assertIn('Logik I · Mock Exam 01', page)
            self.assertFalse((output / 'template.html').exists())
            self.assertIn('function scoreQuestion', page)
            self.assertNotIn('@@', page)
            self.assertNotIn('<script src=', page)
            self.assertNotIn('<link ', page)
            index = (output / 'index.html').read_text()
            for path in (ROOT / 'exams').glob('*.json'):
                self.assertIn(f'{path.stem}.html', index)
            self.assertIn('href="index.html">← Übersicht</a>', page)
            self.assertNotIn('<script src=', index)
            self.assertNotIn('<link ', index)
            self.assertFalse(list(output.rglob('*.pdf')))

    def test_index_discovers_future_exams_and_separates_sheets(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input'
            source.mkdir()
            output = Path(directory) / 'output'
            # Unsorted inputs; no hardcoded sheet-10/11 navigation.
            slugs = ['mock-10', 'sheet-10', 'zukunft', 'sheet-2', 'mock-2', 'mock-1']
            for slug in slugs:
                exam = copy.deepcopy(self.exam)
                exam['title'] = f'Titel {slug}'
                (source / f'{slug}.json').write_text(json.dumps(exam))
            builder.build(source, output)
            index = (output / 'index.html').read_text()
            links = list(dict.fromkeys(LinkParser(index).links))
            self.assertEqual(links, ['zukunft.html', 'mock-10.html', 'mock-2.html',
                                     'mock-1.html', 'sheet-10.html', 'sheet-2.html',
                                     'glossar.html', 'baumregeln.html'])
            self.assertLess(index.index('id="exams"'), index.index('id="sheets"'))
            self.assertNotIn('id="demo"', index)
            self.assertNotIn('template.html', index)
            self.assertEqual(index.count('<article class="exam-card">'), len(slugs))
            sheets = index.split('<section aria-labelledby="sheets">')[1].split('</section>')[0]
            mocks = index.split('<section aria-labelledby="exams">')[1].split('</section>')[0]
            self.assertIn('<h2 id="sheets">Übungsblätter</h2>', sheets)
            self.assertIn('<h2 id="exams">Mock Exams</h2>', mocks)
            self.assertNotIn('mock-2.html', sheets)
            self.assertNotIn('sheet-2.html', mocks)
            self.assertNotIn('Probeklausur', index)
            for slug in slugs:
                self.assertTrue((output / f'{slug}.html').is_file())

    def test_published_sheets_are_newest_first(self):
        exams = [(path.stem, json.loads(path.read_text()))
                 for path in sorted((ROOT / 'exams').glob('*.json'))]
        index = builder.render_index(exams)
        sheets = index.split('<section aria-labelledby="sheets">')[1].split('</section>')[0]
        self.assertLess(sheets.index('sheet-11.html'), sheets.index('sheet-10.html'))

    def test_published_titles_use_consistent_scheme(self):
        for path in (ROOT / 'exams').glob('*.json'):
            exam = json.loads(path.read_text())
            kind, number = path.stem.split('-')
            label = {'sheet': 'Übungsblatt', 'mock': 'Mock Exam'}[kind]
            self.assertEqual(exam['title'], f'Logik I · {label} {number}')
            self.assertNotIn('Probeklausur', exam['description'])

    def test_index_counts_formats_and_only_automatic_points(self):
        exam = copy.deepcopy(self.exam)
        exam['questions'] = [
            {'id': 'k', 'prompt': 'Kprim', 'options': ['A', 'B', 'C', 'D'],
             'correct': [True] * 4, 'points': 2},
            {'id': 's', 'type': 'single', 'prompt': 'Single',
             'options': ['A', 'B'], 'correct': [0]},
            {'id': 'm', 'type': 'multiple', 'prompt': 'Multiple',
             'options': ['A', 'B'], 'correct': [0, 1], 'points': 3},
            {'id': 'o', 'type': 'open', 'prompt': 'Written'},
        ]
        builder.validate(exam)
        index = builder.render_index([('new-exam', exam)])
        self.assertIn('4 Aufgaben · 6 automatisch erreichbare Punkte', index)
        self.assertIn('1 Kprim · 1 Einzelauswahl · 1 Mehrfachauswahl · 1 offen', index)
        self.assertNotIn('id="demo"', index)
        exam['questions'][0]['points'] = 2.5
        self.assertIn('6,5 automatisch erreichbare Punkte',
                      builder.render_index([('fractional', exam)]))
        exam['questions'] = [exam['questions'][-1]]
        index = builder.render_index([('open-only', exam)])
        self.assertIn('1 Aufgabe · 0 automatisch erreichbare Punkte', index)
        self.assertIn('0 Kprim · 0 Einzelauswahl · 0 Mehrfachauswahl · 1 offen', index)

    def test_index_shows_duration_when_provided(self):
        self.exam['duration_minutes'] = 30
        index = builder.render_index([('mock-test', self.exam)])
        self.assertIn('</h3><span class="exam-duration">30 Min.</span></div>', index)
        self.assertNotIn('<p class="exam-counts">30', index)
        self.assertNotIn('Dauer:', index)
        self.exam['duration_minutes'] = 20
        index = builder.render_index([('mock-test', self.exam)])
        self.assertIn('</h3><span class="exam-duration">20 Min.</span></div>', index)
        del self.exam['duration_minutes']
        index = builder.render_index([('sheet-test', self.exam)])
        self.assertNotIn('<span class="exam-duration">', index)
        self.assertNotIn('<p class="exam-counts"> · ', index)

    def test_card_summary_is_short_and_escaped(self):
        self.exam['title'] = '<b>Titel & Test</b>'
        self.exam['description'] = '<script>kurz</script>. Lange Bewertungsnotizen. ' * 30
        card = builder.render_card('future', self.exam)
        self.assertIn('&lt;b&gt;Titel &amp; Test&lt;/b&gt;', card)
        self.assertIn('&lt;script&gt;kurz&lt;/script&gt;.', card)
        self.assertNotIn('Lange Bewertungsnotizen', card)
        self.exam['description'] = 'Sehr lange Beschreibung ' * 100
        card = builder.render_card('future', self.exam)
        summary = card.split('<p>')[1].split('</p>')[0]
        self.assertLessEqual(len(summary), 180)
        self.assertTrue(summary.endswith('…'))
        self.exam['description'] = ''
        self.assertIn('Aufgaben zum selbstständigen Üben',
                      builder.render_card('future', self.exam))

    def test_relative_links_work_on_pages_and_offline(self):
        slug = 'future #? & Übung'
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input'
            source.mkdir()
            (source / f'{slug}.json').write_text(json.dumps(self.exam))
            output = Path(directory) / 'site'
            builder.build(source, output)
            index = (output / 'index.html').read_text()
            page = (output / f'{slug}.html').read_text()
            for base in ('https://lnhrnndz.github.io/Logik/', output.as_uri() + '/'):
                for href in LinkParser(index).links:
                    target = urlsplit(urljoin(base + 'index.html', href))
                    self.assertFalse(target.query or target.fragment)
                    expected = (href.removesuffix('.html')
                                if href in ('baumregeln.html', 'glossar.html') else slug)
                    self.assertEqual(unquote(target.path),
                                     unquote(urlsplit(base).path) + expected + '.html')
                    self.assertTrue((output / (expected + '.html')).is_file())
                self.assertEqual(LinkParser(page).links, ['index.html'])
                self.assertEqual(urljoin(base + 'exam.html', 'index.html'),
                                 base + 'index.html')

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

    def test_compact_mock_header(self):
        exam = json.loads((ROOT / 'exams/mock-01.json').read_text())
        page = builder.render(exam)
        header = page.split('<header>')[1].split('</header>')[0]
        self.assertIn('30 Minuten · 12 Aufgaben · ohne Hilfsmittel', header)
        self.assertIn('Auswahlaufgaben: max. 18 Punkte.', header)
        self.assertIn('nicht im Punktetotal', header)
        self.assertIn('Beim Neuladen oder Schließen gehen Antworten verloren', header)
        for label in ('Bewertungsregeln', 'Logische Konventionen',
                      'Bedienung &amp; Datenschutz'):
            self.assertIn(f'<summary>{label}</summary>', header)
        self.assertEqual(header.count('<details>'), 3)
        self.assertNotIn('<details open', header)
        import re
        visible = re.sub(r'<details>.*?</details>', '', header, flags=re.S)
        visible = re.sub(r'<h1.*?</h1>', '', visible, flags=re.S)
        visible = re.sub(r'<[^>]+>', ' ', visible) + ' ' + exam['description']
        self.assertLess(len(visible.split()), 100)
        self.assertLessEqual(len(exam['description'].split()), 40)

    def test_optional_header_metadata_is_validated_and_escaped(self):
        page = builder.render(self.exam)
        self.assertNotIn('<summary>Logische Konventionen</summary>', page)
        self.exam.update(duration_minutes=15, aids='<b>Keine</b>',
                         conventions='<script>nicht ausführen</script>')
        page = builder.render(self.exam)
        self.assertIn('15 Minuten · 4 Aufgaben · &lt;b&gt;Keine&lt;/b&gt;', page)
        self.assertIn('&lt;script&gt;nicht ausführen&lt;/script&gt;', page)
        for field, value in [('duration_minutes', True), ('duration_minutes', 0),
                             ('duration_minutes', 1.5), ('aids', ''),
                             ('conventions', 12)]:
            with self.subTest(field=field, value=value):
                exam = copy.deepcopy(self.exam)
                exam[field] = value
                with self.assertRaises(ValueError):
                    builder.validate(exam)
        self.exam['questions'] = [{'id': 'o', 'type': 'open', 'prompt': 'Text'}]
        page = builder.render(self.exam)
        self.assertIn('15 Minuten · 1 Aufgabe', page)
        self.assertIn('max. 0 Punkte.', page)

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

    def test_content_version_is_deterministic_and_tracks_source_changes(self):
        def embedded(exam):
            page = builder.render(exam)
            return json.loads(page.split('<script id="exam-data" type="application/json">')[1]
                              .split('</script>')[0])
        original = copy.deepcopy(self.exam)
        data = embedded(self.exam)
        self.assertRegex(data['content_version'], r'^sha256:[0-9a-f]{64}$')
        self.assertEqual(data['id'], self.exam['id'])
        self.assertEqual(self.exam, original)  # Render never mutates the source.
        reordered = dict(reversed(list(self.exam.items())))
        self.assertEqual(embedded(reordered)['content_version'], data['content_version'])
        for change in ('prompt', 'points', 'correct', 'topics'):
            exam = copy.deepcopy(self.exam)
            q = exam['questions'][0]
            q[change] = {'prompt': 'Changed', 'points': 3, 'correct': [0],
                         'topics': ['T-equivalence']}[change]
            self.assertNotEqual(embedded(exam)['content_version'], data['content_version'])
            self.assertEqual(embedded(exam)['id'], data['id'])
        legacy = copy.deepcopy(self.exam)
        del legacy['id']
        self.assertEqual(embedded(legacy)['id'], embedded(legacy)['content_version'])

    def test_metadata_validation(self):
        for field, values in [('task_families', [[], ['wrong'], ['F01-consequence'] * 2, 'F01-consequence']),
                              ('topics', [[], ['wrong'], ['T-entailment'] * 2, [None]])]:
            for value in values:
                exam = copy.deepcopy(self.exam)
                exam['questions'][0][field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    builder.validate(exam)
        for value in ('', 3, None):
            exam = copy.deepcopy(self.exam)
            exam['id'] = value
            with self.assertRaises(ValueError):
                builder.validate(exam)

    def test_empty_input_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with self.assertRaises(ValueError):
                builder.build(path, path / 'output')


if __name__ == '__main__':
    unittest.main()
