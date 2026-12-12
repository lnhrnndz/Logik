#!/usr/bin/env python3
"""Build portable, dependency-free exams from JSON (Python 3.10+)."""
import argparse
import html
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def validate(exam):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def text(value):
        return isinstance(value, str) and bool(value.strip())

    require(isinstance(exam, dict), 'Exam must be an object')
    require(text(exam.get('title')), 'Exam needs a title')
    require(isinstance(exam.get('description', ''), str), 'Description must be text')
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
    # Keep data inert even if a question contains HTML/script-looking text.
    data = json.dumps(exam, ensure_ascii=False, allow_nan=False)
    data = data.replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
    template = (ROOT / 'web/template.html').read_text(encoding='utf-8')
    replacements = {
        'TITLE': html.escape(exam['title']),
        'STYLE': (ROOT / 'web/style.css').read_text(encoding='utf-8'),
        'DATA': data,
        'SCRIPT': (ROOT / 'web/app.js').read_text(encoding='utf-8'),
    }
    return re.sub(r'@@(TITLE|STYLE|DATA|SCRIPT)@@',
                  lambda match: replacements[match[1]], template)


def build(input_dir, output_dir):
    paths = sorted(input_dir.glob('*.json'))
    if not paths:
        raise ValueError(f'No exam JSON files in {input_dir}')
    # Validate/render everything before writing output.
    exams = [(p.stem, json.loads(p.read_text(encoding='utf-8'))) for p in paths]
    pages = [(slug, exam, render(exam)) for slug, exam in exams]
    output_dir.mkdir(parents=True, exist_ok=True)
    for slug, exam, content in pages:
        (output_dir / f'{slug}.html').write_text(content, encoding='utf-8')
    links = '\n'.join(
        f'<li><a href="{html.escape(slug, quote=True)}.html">{html.escape(exam["title"])}</a>'
        f'<p>{html.escape(exam.get("description", ""))}</p></li>'
        for slug, exam, _ in pages
    )
    css = (ROOT / 'web/style.css').read_text(encoding='utf-8')
    index = f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Logik I · Probeklausuren</title><style>{css}</style></head>
<body><main><header><p class="eyebrow">Logik I · Selbststudium</p>
<h1>Probeklausuren</h1><p>Wähle eine Klausur. Jede Seite funktioniert auch offline:
Link speichern oder die HTML-Datei herunterladen und weitergeben.</p></header>
<ul class="exam-list">{links}</ul>
<p class="muted">Inoffizielles Lernangebot. Keine Verbindung zur Universität.
Die kurzen Template-Fragen sind keine vollständige Probeklausur.</p>
</main></body></html>'''
    (output_dir / 'index.html').write_text(index, encoding='utf-8')
    print(f'Built {len(pages)} exam(s) and index in {output_dir}')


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
