#!/usr/bin/env python3
"""Build portable, dependency-free exams from JSON (Python 3.10+)."""
import argparse
from collections import Counter
import html
import hashlib
import json
import math
from pathlib import Path
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]


def validate(exam):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def text(value):
        return isinstance(value, str) and bool(value.strip())

    require(isinstance(exam, dict), 'Exam must be an object')
    require(text(exam.get('title')), 'Exam needs a title')
    if 'id' in exam:
        require(text(exam['id']), 'Exam id must be nonempty text')
    require(isinstance(exam.get('description', ''), str), 'Description must be text')
    for field in ('aids', 'conventions'):
        if field in exam:
            require(text(exam[field]), f'{field} must be nonempty text')
    if 'duration_minutes' in exam:
        require(type(exam['duration_minutes']) is int and exam['duration_minutes'] > 0,
                'duration_minutes must be a positive integer')
    questions = exam.get('questions')
    require(isinstance(questions, list) and bool(questions), 'Exam needs questions')
    ids = set()
    for q in questions:
        require(isinstance(q, dict), 'Each question must be an object')
        key = q.get('id')
        require(text(key), 'Each question needs a text id')
        require(key not in ids, f'Duplicate question id: {key}')
        ids.add(key)
        require(text(q.get('prompt')), f'{key}: missing prompt')
        for field, pattern in (('task_families', r'F\d{2}-[a-z-]+'),
                               ('topics', r'T-[a-z-]+')):
            if field in q:
                values = q[field]
                require(isinstance(values, list) and bool(values)
                        and all(isinstance(v, str) and re.fullmatch(pattern, v) for v in values)
                        and len(set(values)) == len(values),
                        f'{key}: {field} must contain distinct blueprint identifiers')
        kind = q.get('type', 'kprim')
        require(kind in ('kprim', 'single', 'multiple', 'open'), f'{key}: unknown type')
        for field in ('solution', 'source'):
            require(isinstance(q.get(field, ''), str), f'{key}: {field} must be text')
        if kind == 'open':
            require('correct' not in q and 'points' not in q,
                    f'{key}: open questions are ungraded; omit correct/points')
            continue
        points = q.get('points', 1)
        require(type(points) in (int, float) and math.isfinite(points) and points > 0,
                f'{key}: points must be a positive finite number')
        options = q.get('options')
        require(isinstance(options, list) and len(options) >= 2 and all(map(text, options)),
                f'{key}: provide at least two text options')
        require(len(set(options)) == len(options), f'{key}: duplicate options')
        correct = q.get('correct')
        if kind == 'kprim':
            require(len(options) == 4, f'{key}: Kprim needs exactly four statements')
            require(isinstance(correct, list) and len(correct) == 4
                    and all(type(answer) is bool for answer in correct),
                    f'{key}: Kprim correct must contain four booleans')
            continue
        require(isinstance(correct, list) and bool(correct), f'{key}: correct must be a nonempty array')
        require(all(type(i) is int and 0 <= i < len(options) for i in correct),
                f'{key}: correct contains an invalid zero-based index')
        require(len(set(correct)) == len(correct), f'{key}: duplicate correct indices')
        require(kind != 'single' or len(correct) == 1, f'{key}: single needs exactly one answer')
    return exam


def render(exam):
    validate(exam)
    # Hash canonical source content, not build time or generated UI code.
    canonical = json.dumps(exam, ensure_ascii=False, allow_nan=False,
                           sort_keys=True, separators=(',', ':'))
    version = 'sha256:' + hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    published = {**exam, 'id': exam.get('id', version), 'content_version': version}
    # Keep data inert even if a question contains HTML/script-looking text.
    data = json.dumps(published, ensure_ascii=False, allow_nan=False)
    data = data.replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
    template = (ROOT / 'web/template.html').read_text(encoding='utf-8')
    total = len(exam['questions'])
    metadata = []
    if 'duration_minutes' in exam:
        metadata.append(f"{exam['duration_minutes']} Minuten")
    metadata.append(f"{total} {'Aufgabe' if total == 1 else 'Aufgaben'}")
    if 'aids' in exam:
        metadata.append(exam['aids'])
    points = sum(q.get('points', 1) for q in exam['questions']
                 if q.get('type', 'kprim') != 'open')
    points_label = f'{points:g}'.replace('.', ',')
    scoring = f'Auswahlaufgaben: max. {points_label} Punkte.'
    if any(q.get('type') == 'open' for q in exam['questions']):
        scoring += ' Schriftliche Aufgaben: separate Selbstkontrolle, nicht im Punktetotal.'
    conventions = ''
    if 'conventions' in exam:
        conventions = ('<details><summary>Logische Konventionen</summary><p>'
                       + html.escape(exam['conventions']) + '</p></details>')
    replacements = {
        'TITLE': html.escape(exam['title']),
        'METADATA': html.escape(' · '.join(metadata)),
        'SCORING': scoring,
        'CONVENTIONS': conventions,
        'STYLE': (ROOT / 'web/style.css').read_text(encoding='utf-8'),
        'DATA': data,
        'SCRIPT': (ROOT / 'web/app.js').read_text(encoding='utf-8'),
    }
    return re.sub(r'@@(TITLE|METADATA|SCORING|CONVENTIONS|STYLE|DATA|SCRIPT)@@',
                  lambda match: replacements[match[1]], template)


def validate_glossary(sections):
    """Validate the plain-text glossary without modifying its source data."""
    def text(value):
        return isinstance(value, str) and bool(value.strip())

    if not isinstance(sections, list) or not sections:
        raise ValueError('Glossary must be a nonempty array of sections')
    ids = set()
    for section in sections:
        if not isinstance(section, dict):
            raise ValueError('Each glossary section must be an object')
        key = section.get('id')
        if not isinstance(key, str) or not re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*', key):
            raise ValueError('Glossary section id must be a kebab-case identifier')
        if key in ids:
            raise ValueError(f'Duplicate glossary section id: {key}')
        ids.add(key)
        if not text(section.get('title')):
            raise ValueError(f'{key}: glossary section needs a title')
        if 'note' in section and not text(section['note']):
            raise ValueError(f'{key}: glossary note must be nonempty text')
        entries = section.get('entries')
        if not isinstance(entries, list) or not entries:
            raise ValueError(f'{key}: glossary section needs entries')
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f'{key}: each glossary entry must be an object')
            for field in ('term', 'definition', 'source'):
                if not text(entry.get(field)):
                    raise ValueError(f'{key}: glossary {field} must be nonempty text')
    return sections


def render_glossary(sections):
    validate_glossary(sections)
    total = sum(len(section['entries']) for section in sections)
    options = []
    rendered = []
    for section in sections:
        key = section['id']
        title = html.escape(section['title'])
        count = len(section['entries'])
        options.append(f'<option value="{key}">{title} ({count})</option>')
        note = ('<p class="glossary-note">' + html.escape(section['note']) + '</p>'
                if 'note' in section else '')
        rows = []
        for entry in section['entries']:
            rows.append('<tr class="glossary-row"><th scope="row" class="term">'
                        + html.escape(entry['term']) + '</th><td class="definition">'
                        + html.escape(entry['definition']) + '</td><td class="source">'
                        + html.escape(entry['source']) + '</td></tr>')
        rendered.append(f'''<section class="glossary-section" id="topic-{key}" aria-labelledby="heading-{key}">
<h2 id="heading-{key}">{title} <span class="topic-count">({count})</span></h2>
{note}
<table><caption class="sr-only">{title} · Begriffe, Definitionen und Quellen</caption>
<colgroup><col class="term-column"><col class="definition-column"><col class="source-column"></colgroup>
<thead><tr><th scope="col">Begriff</th><th scope="col">Definition</th><th scope="col">Quelle (VL:Folie)</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></section>''')
    replacements = {
        'STYLE': (ROOT / 'web/style.css').read_text(encoding='utf-8') + '\n'
                 + (ROOT / 'web/glossar.css').read_text(encoding='utf-8'),
        'SCRIPT': (ROOT / 'web/glossar.js').read_text(encoding='utf-8'),
        'OPTIONS': ''.join(options),
        'SECTIONS': '\n'.join(rendered),
        'TOTAL': str(total),
        'TOPICS': str(len(sections)),
    }
    template = (ROOT / 'web/glossar.html').read_text(encoding='utf-8')
    return re.sub(r'@@(STYLE|SCRIPT|OPTIONS|SECTIONS|TOTAL|TOPICS)@@',
                  lambda match: replacements[match[1]], template)


def render_card(slug, exam):
    counts = Counter(q.get('type', 'kprim') for q in exam['questions'])
    points = sum(q.get('points', 1) for q in exam['questions']
                 if q.get('type', 'kprim') != 'open')
    description = ' '.join(exam.get('description', '').split())
    summary = re.split(r'(?<=[.!?])\s+', description, maxsplit=1)[0]
    if len(summary) > 180:
        summary = summary[:177].rsplit(' ', 1)[0] + '…'
    summary = summary or 'Aufgaben zum selbstständigen Üben und Auswerten.'
    href = html.escape(quote(slug, safe='') + '.html', quote=True)
    title = html.escape(exam['title'])
    total = len(exam['questions'])
    question_label = 'Aufgabe' if total == 1 else 'Aufgaben'
    points_label = f'{points:g}'.replace('.', ',')
    formats = ' · '.join(f'{counts[kind]} {label}' for kind, label in (
        ('kprim', 'Kprim'), ('single', 'Einzelauswahl'),
        ('multiple', 'Mehrfachauswahl'), ('open', 'offen')))
    return f'''<li><article class="exam-card">
<h3><a href="{href}">{title}</a></h3>
<p>{html.escape(summary)}</p>
<p class="exam-counts">{total} {question_label} · {points_label} automatisch erreichbare Punkte</p>
<p class="muted">{formats}</p>
<a class="exam-start" href="{href}">Aufgaben öffnen <span aria-hidden="true">→</span><span class="sr-only">: {title}</span></a>
</article></li>'''


def render_index(exams):
    sections = []
    for section_id, heading, description in (
        ('exams', 'Mock Exams',
         'Neu erstellte Übungsprüfungen, keine Abschriften und keine offiziellen Prüfungen.'),
        ('sheets', 'Übungsblätter',
         'Transkribierte Kursaufgaben mit den offiziellen Lösungsschlüsseln.'),
        ('demo', 'Website ausprobieren',
         'Die Template-Demo zeigt die Fragetypen. Sie ist kein vollständiges Mock Exam.'),
    ):
        section_exams = reversed(exams) if section_id == 'exams' else exams
        cards = [render_card(slug, exam) for slug, exam in section_exams
                 if ('demo' if slug == 'template' else
                     'sheets' if slug.startswith('sheet-') else 'exams') == section_id]
        if cards:
            sections.append(f'<section aria-labelledby="{section_id}">'
                            f'<h2 id="{section_id}">{html.escape(heading)}</h2>'
                            f'<p class="muted">{description}</p>'
                            f'<ul class="exam-list">{"".join(cards)}</ul></section>')
    css = (ROOT / 'web/style.css').read_text(encoding='utf-8')
    return f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Logik I · Übungsübersicht</title><style>{css}</style></head>
<body><main><header><p class="eyebrow">Logik I · Selbststudium</p>
<h1>Logik üben. Schritt für Schritt.</h1>
<p>Wähle ein Übungsblatt oder ein Mock Exam. Bearbeite die Aufgaben in deinem
Tempo und werte deine Antworten direkt im Browser aus.</p>
<p class="rules">Automatische Punkte zählen nur für Auswahlaufgaben.
Offene Aufgaben dienen der Selbstkontrolle. Die Übungspunkte sind keine offizielle Klausurnote.</p>
</header>
{''.join(sections)}
<section aria-labelledby="reference">
<h2 id="reference">Nachschlagen</h2>
<p><a href="baumregeln.html">Baumregeln kompakt · AL &amp; PL</a> —
Kompakte Regeltabellen: α/β und AB/EB auf Seite 1, formale Schreibweise auf Seite 2.
Auch einzeln offline nutzbar.</p>
<p><a href="glossar.html">Glossar · Logik I</a> —
Begriffe und Definitionen mit Vorlesungsquellen, durchsuchbar und nach Themen filterbar.
Offline lesbar; beim Drucken wird immer das vollständige Glossar ausgegeben.</p>
</section>
<footer>Inoffizielles Lernangebot · Keine Verbindung zur Universität.
Jede Aufgabenseite funktioniert auch einzeln offline: HTML-Datei speichern und öffnen.
Antworten bleiben im Browser und gehen beim Neuladen verloren.</footer>
</main></body></html>'''


def build(input_dir, output_dir):
    # Natural filename order keeps future sheet-2 before sheet-10, for example.
    paths = sorted(input_dir.glob('*.json'), key=lambda p: [
        int(part) if part.isdigit() else part.casefold()
        for part in re.split(r'(\d+)', p.name)])
    if not paths:
        raise ValueError(f'No exam JSON files in {input_dir}')
    # Reference filenames must never be overwritten by an exam.
    for path in paths:
        if path.stem.casefold() in ('index', 'baumregeln', 'glossar'):
            raise ValueError(f'Exam filename {path.name} is reserved for a reference or index page')
    # Validate/render everything before writing output.
    exams = [(p.stem, json.loads(p.read_text(encoding='utf-8'))) for p in paths]
    pages = [(slug, exam, render(exam)) for slug, exam in exams]
    index = render_index(exams)
    reference = (ROOT / 'web/baumregeln.html').read_text(encoding='utf-8')
    glossary = render_glossary(json.loads(
        (ROOT / 'web/glossar.json').read_text(encoding='utf-8')))
    output_dir.mkdir(parents=True, exist_ok=True)
    for slug, exam, content in pages:
        (output_dir / f'{slug}.html').write_text(content, encoding='utf-8')
    (output_dir / 'index.html').write_text(index, encoding='utf-8')
    (output_dir / 'baumregeln.html').write_text(reference, encoding='utf-8')
    (output_dir / 'glossar.html').write_text(glossary, encoding='utf-8')
    print(f'Built {len(pages)} exam(s), index, Baumregeln and glossary in {output_dir}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ROOT / 'exams')
    parser.add_argument('--output', type=Path, default=ROOT / 'site')
    args = parser.parse_args()
    try:
        build(args.input, args.output)
    except (ValueError, OSError) as error:
        parser.exit(1, f'Build failed: {error}\n')


if __name__ == '__main__':
    main()
