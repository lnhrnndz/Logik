import copy
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('build', ROOT / 'scripts/build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class GlossaryParser(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.rows = []
        self.rows_by_section = {}
        self.section = None
        self.links = []
        self.external = []
        self.data = []
        self.ids = []
        self.scripts = 0
        self.row = None
        self.cell = None
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs['href'])
        if tag == 'section' and attrs.get('class') == 'glossary-section':
            self.section = attrs['id']
            self.rows_by_section[self.section] = []
            assert 'hidden' not in attrs, 'Topics must work without JavaScript'
        if tag == 'script':
            self.scripts += 1
        if tag in ('link', 'iframe', 'img') or 'src' in attrs:
            self.external.append((tag, attrs))
        if tag == 'tr' and attrs.get('class') == 'glossary-row':
            self.row = []
            assert 'hidden' not in attrs, 'Glossary content must work without JavaScript'
        if tag in ('th', 'td') and self.row is not None:
            self.cell = []

    def handle_data(self, text):
        self.data.append(text)
        if self.cell is not None:
            self.cell.append(text)

    def handle_endtag(self, tag):
        if tag in ('th', 'td') and self.cell is not None:
            self.row.append(''.join(self.cell))
            self.cell = None
        if tag == 'tr' and self.row is not None:
            self.rows.append(self.row)
            self.rows_by_section[self.section].append(self.row)
            self.row = None
        if tag == 'section':
            self.section = None


class GlossaryTests(unittest.TestCase):
    def setUp(self):
        # Synthetic UI fixture, not course glossary content.
        self.sections = [
            {'id': 'erstes-thema', 'title': 'Thema Eins', 'note': 'Ein Hinweis.\nZweite Zeile.',
             'entries': [{'term': 'Ein Begriff', 'definition': 'Eine Definition.\nEine zweite Zeile.',
                          'source': '09:15–16'}]},
            {'id': 'zweites-thema', 'title': 'Thema Zwei',
             'entries': [{'term': 'Zweiter Begriff', 'definition': 'Weiterer Text.',
                          'source': '10:4'}]},
        ]

    def test_source_data_validates(self):
        sections = json.loads((ROOT / 'web/glossar.json').read_text(encoding='utf-8'))
        self.assertIs(builder.validate_glossary(sections), sections)
        page = GlossaryParser(builder.render_glossary(sections))
        self.assertEqual(page.rows_by_section, {
            'topic-' + section['id']: [[entry[field] for field in ('term', 'definition', 'source')]
                                      for entry in section['entries']]
            for section in sections})

    def test_server_rendered_rows_notes_counts_and_navigation(self):
        original = copy.deepcopy(self.sections)
        page = builder.render_glossary(self.sections)
        parsed = GlossaryParser(page)
        self.assertEqual(self.sections, original)
        self.assertEqual(parsed.rows, [
            ['Ein Begriff', 'Eine Definition.\nEine zweite Zeile.', '09:15–16'],
            ['Zweiter Begriff', 'Weiterer Text.', '10:4']])
        self.assertIn('Ein Hinweis.\nZweite Zeile.', parsed.data)
        self.assertIn('2 von 2 Begriffen · 2 von 2 Themen', page)
        self.assertIn('<option value="erstes-thema">Thema Eins (1)</option>', page)
        self.assertIn('<form id="glossary-controls"', page)
        self.assertIn('aria-live="polite"', page)
        self.assertIn('<noscript>', page)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        self.assertIn('topic-erstes-thema', parsed.ids)
        self.assertIn('Vorlesungen 01–11', page)
        self.assertIn('keine offiziellen Definitionen', page)
        self.assertIn('eigene Lernbeispiele', page)
        self.assertEqual(parsed.links, ['index.html', 'baumregeln.html'])
        self.assertIn('href="baumregeln.html">Zu den Baumregeln →</a>', page)
        self.assertFalse(parsed.external)
        self.assertEqual(parsed.scripts, 1)
        self.assertNotIn('@@', page)
        self.assertNotIn('fetch(', page)
        self.assertNotIn('localStorage', page)
        self.assertNotIn('@import', page)
        self.assertNotIn('url(', page)

    def test_every_content_field_is_escaped_once_as_plain_text(self):
        payload = '<script>alert("x")</script> & <b>Text</b> @@SCRIPT@@'
        section = self.sections[0]
        section.update(title=payload, note=payload)
        section['entries'] = [dict.fromkeys(('term', 'definition', 'source'), payload)]
        page = builder.render_glossary([section])
        parsed = GlossaryParser(page)
        self.assertEqual(parsed.rows, [[payload] * 3])
        self.assertNotIn(payload, page)
        self.assertEqual(parsed.scripts, 1)
        self.assertIn('&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;', page)
        self.assertIn('@@SCRIPT@@', ''.join(parsed.data))  # No recursive substitution.
        self.assertFalse(parsed.external)

    def test_compound_source_references_remain_plain_text(self):
        source = '03:15, 17, 19; 10:19'
        self.sections[0]['entries'][0]['source'] = source
        parsed = GlossaryParser(builder.render_glossary(self.sections))
        self.assertEqual(parsed.rows[0][2], source)
        self.assertEqual(parsed.links, ['index.html', 'baumregeln.html'])

    def test_invalid_sections_are_rejected(self):
        for value in (None, {}, [], 'text', [None], ['text']):
            with self.subTest(value=value), self.assertRaises(ValueError):
                builder.validate_glossary(value)
        for field, value in [('id', ''), ('id', 'Upper'), ('id', 'bad_id'),
                             ('id', 'bad--id'), ('id', 'x" onclick="x'),
                             ('id', None), ('title', ''), ('title', 1),
                             ('note', None), ('note', ''), ('entries', []),
                             ('entries', {}), ('entries', [None])]:
            sections = copy.deepcopy(self.sections)
            sections[0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                builder.validate_glossary(sections)
        sections = copy.deepcopy(self.sections)
        sections[1]['id'] = sections[0]['id']
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            builder.validate_glossary(sections)
        for field in ('id', 'title', 'entries'):
            section = copy.deepcopy(self.sections[0])
            del section[field]
            with self.subTest(missing=field), self.assertRaises(ValueError):
                builder.validate_glossary([section])

    def test_invalid_entries_are_rejected(self):
        for field in ('term', 'definition', 'source'):
            for value in (None, '', '  ', 2, [], True):
                sections = copy.deepcopy(self.sections)
                sections[0]['entries'][0][field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    builder.render_glossary(sections)
            sections = copy.deepcopy(self.sections)
            del sections[0]['entries'][0][field]
            with self.subTest(missing=field), self.assertRaises(ValueError):
                builder.validate_glossary(sections)

    def test_print_css_restores_filtered_rows_and_repeats_headers(self):
        css = (ROOT / 'web/glossar.css').read_text()
        printed = css.split('@media print {', 1)[1]
        self.assertIn('.glossary-section[hidden] { display: block !important; }', printed)
        self.assertIn('.glossary-row[hidden] { display: table-row !important; }', printed)
        self.assertIn('display: table-header-group', printed)
        self.assertIn('break-inside: avoid', printed)
        self.assertIn('overflow: visible', printed)
        self.assertIn('size: A4', css)
        self.assertNotIn('max-height:', css)

    def test_build_publishes_complete_standalone_glossary_and_offline_links(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            builder.build(ROOT / 'exams', output)
            glossary = (output / 'glossar.html').read_text()
            self.assertEqual(glossary, builder.render_glossary(json.loads(
                (ROOT / 'web/glossar.json').read_text())))
            index = (output / 'index.html').read_text()
            self.assertIn('href="glossar.html"', index)
            reference = (output / 'baumregeln.html').read_text()
            self.assertEqual(GlossaryParser(reference).links, ['index.html', 'glossar.html'])
            self.assertIn('href="glossar.html">Zum Glossar →</a>', reference)
            for filename, page in [('index.html', index), ('glossar.html', glossary),
                                   ('baumregeln.html', reference)]:
                parsed = GlossaryParser(page)
                for base in ('https://example.org/Logik/', output.as_uri() + '/'):
                    for href in parsed.links:
                        target = urlsplit(urljoin(base + filename, href))
                        self.assertFalse(target.query or target.fragment)
                        self.assertTrue(target.path.startswith(urlsplit(base).path))
                        self.assertTrue((output / unquote(target.path.rsplit('/', 1)[1])).is_file())

    def test_reserved_slugs_fail_before_writing_even_with_invalid_exam(self):
        for slug in ('glossar', 'baumregeln', 'index', 'Glossar', 'BAUMREGELN'):
            with self.subTest(slug=slug), tempfile.TemporaryDirectory() as directory:
                source = Path(directory) / 'input'
                source.mkdir()
                (source / f'{slug}.json').write_text('{}')
                output = Path(directory) / 'output'
                with self.assertRaisesRegex(ValueError, 'reserved'):
                    builder.build(source, output)
                self.assertFalse(output.exists())

    def test_invalid_glossary_prevents_partial_build_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'site'
            with patch.object(builder, 'render_glossary', side_effect=ValueError('Bad glossary')):
                with self.assertRaisesRegex(ValueError, 'Bad glossary'):
                    builder.build(ROOT / 'exams', output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
