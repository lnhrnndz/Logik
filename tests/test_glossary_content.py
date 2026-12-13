"""Regression checks for the course glossary, without requiring private PDFs."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SLIDE_COUNTS = {1: 26, 2: 14, 3: 25, 4: 27, 5: 18, 6: 14,
                7: 21, 8: 19, 9: 27, 10: 20, 11: 16}


class GlossaryContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = json.loads((ROOT / 'web/glossar.json').read_text(encoding='utf-8'))
        cls.entries = {entry['term']: entry for section in cls.sections
                       for entry in section['entries']}

    def test_topic_and_term_coverage(self):
        self.assertEqual(len(self.sections), 14)
        self.assertEqual(len(self.entries), 256)
        self.assertEqual(sum(len(s['entries']) for s in self.sections), len(self.entries))
        self.assertEqual({s['id'] for s in self.sections}, {
            'frei-offen-rein', 'aussagen-schluesse', 'semantische-begriffe',
            'beziehungen', 'mengen', 'operatoren-junktoren', 'formelaufbau',
            'metasprache', 'bewertungen', 'praedikatenlogik', 'formalisieren',
            'schlussformen', 'kalkuele-baeume', 'oppositionen',
        })

    def test_every_source_is_a_valid_lecture_slide_anchor(self):
        lectures = set()
        for term, entry in self.entries.items():
            with self.subTest(term=term):
                for anchor in entry['source'].split('; '):
                    self.assertRegex(anchor, r'^\d{2}:\d+(?:[–, ]+\d+)*$')
                    lecture, slides = anchor.split(':')
                    lecture = int(lecture)
                    lectures.add(lecture)
                    for slide in re.split('[,– ]+', slides):
                        self.assertGreaterEqual(int(slide), 1)
                        self.assertLessEqual(int(slide), SLIDE_COUNTS[lecture])
        self.assertEqual(lectures, set(range(1, 12)))

    def test_course_specific_conventions_remain_explicit(self):
        conventions = {
            'Reine Formel': ('keine Individuenkonstanten', 'Prädikatkonstanten sind erlaubt'),
            'Geschlossene Formel / Satz von PL': ('keine freien Variablenvorkommnisse',),
            'Offene Formel': ('mindestens ein freies Variablenvorkommnis',),
            'Disjunktion / Kontravalenz / ausschliessendes Oder': ('genau ein Glied',),
            'Polnische Notation': ('N, K, A, M, B',),
            'A, es sei denn, dass B': ('Kursfolien', 'A ↔ ¬B'),
            '⊢ A': ('logisch wahr',),
            'A ⇒ B': ('folgt logisch',),
            'Unmittelbare Teilformel bei PL-Quantoren': ('Einsetzungen von Individuenkonstanten',),
            'γ-Formel': ('∀x Φ und ¬∃x Φ',),
            'δ-Formel': ('∃x Φ und ¬∀x Φ',),
            'Neue Konstante bei EB': ('auf dem bisherigen Ast',),
        }
        for term, fragments in conventions.items():
            with self.subTest(term=term):
                for fragment in fragments:
                    self.assertIn(fragment, self.entries[term]['definition'])


if __name__ == '__main__':
    unittest.main()
