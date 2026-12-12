# Logik I · Probeklausuren

Small, German-language practice exam websites. Each generated exam is a **single
self-contained HTML file**: open it offline, send it to someone, or publish it
on GitHub Pages. No server, npm install, CDN, tracking, or runtime dependencies.

The included `exams/template.json` is a four-question **framework demo**, not the
first complete mock exam. Future exams can be authored one at a time in JSON
without changing the website code.

## Build and use

Requires Python 3.10+ (standard library only):

```sh
python3 scripts/build.py
```

Open `site/index.html` or `site/template.html` directly in a browser. Send
`site/template.html` on its own; recipients do not need Python or the repository.
Print / PDF is also available, but a PDF does not retain interactive grading.

The page supports single-choice and multiple-choice grading, written answers,
optional solution reveals, progress, and restarting. Editing an answer clears
old grading so results cannot become stale. Answers are deliberately not saved:
reloading or closing the page loses the attempt. No answer data is transmitted.

## Create the next exam

1. Copy `exams/template.json` to e.g. `exams/mock-01.json`.
2. Replace its title, description, and questions. Use original practice questions
   based on the course topics, verify each answer, and record source references.
   Student submissions may contain mistakes; use official solutions to check.
3. Run the tests and builder. Share `site/mock-01.html`.

All content is **plain text**, not HTML or Markdown. Unicode logical symbols
(`¬ ∧ ∨ → ↔ ∀ ∃`) and newlines work without a math rendering service.

### Question format

```json
{
  "title": "Logik I · Probeklausur 01",
  "description": "Themen und Hinweise zur Klausur.",
  "questions": [
    {
      "id": "q1",
      "type": "single",
      "prompt": "Welche Formel ist eine Tautologie?",
      "options": ["p ∨ ¬p", "p ∧ ¬p"],
      "correct": [0],
      "points": 2,
      "solution": "p oder seine Negation ist bei jeder Bewertung wahr.",
      "source": "Eigene Aufgabe; Thema: AL, Tautologien."
    }
  ]
}
```

- Every question needs a unique text `id`, `type`, and `prompt`.
- `single`: exactly one correct option. `multiple`: one or more correct options.
- `options`: at least two distinct nonempty strings. `correct`: an array of
  **zero-based option indices**. For a question with no true statements, add an
  explicit “Keine der genannten Antworten” option instead of an empty key.
- `points`: positive finite number, defaults to 1.
- `open`: written question, **not automatically graded**. Omit `options`,
  `correct`, and `points`. `solution` is optional; omit it if unavailable.
- `solution` and `source` are optional text fields on all question types.

Scoring is deliberately simple: full points for the exact correct set, otherwise
zero; no partial credit or penalties. Unanswered choice questions receive zero.
Written questions are excluded from the score denominator. This is **not an
implementation of the university's Kprim or official examination rubric**.
Solutions for written questions can be revealed immediately; choice answer keys
and explanations appear after grading. Keys are embedded in the HTML, so this
is for self-study, not secure assessment.

## GitHub Pages

1. Push the code to GitHub when ready (nothing is pushed automatically locally).
2. In the repository's **Settings → Pages → Build and deployment**, choose
   **GitHub Actions** as the source.
3. The included workflow tests and builds on pushes to `main`, then publishes
   **only `site/`**. Pull requests run the checks without deploying.

Generated pages use relative links and work under a repository subpath. The
workflow builds from a fresh checkout, so local PDFs cannot enter its artifact.
`site/` is ignored: rebuild it rather than committing generated copies.
For local preview over HTTP, optionally run `python3 -m http.server -d site`.

## Development

```sh
python3 -m unittest discover -s tests -v
node --test tests/grading.test.cjs
python3 scripts/build.py
```

Node is only needed for grading tests, not for building or viewing exams.
The builder validates question data before writing pages and escapes embedded
JSON so question text cannot break out of its script element.

- `exams/`: questions and answer keys only.
- `web/`: shared HTML template, CSS, and browser JavaScript.
- `scripts/build.py`: standalone HTML and index builder.
- `tests/`: builder/data validation and exact-set grading tests.
- `docs/course-inventory.md`: cleanup report and likely missing sources.
- `course-materials/`: **ignored local PDFs and cleanup manifest**.

Keep PDFs, students' names/grades, and private submissions out of question data
and Git. The original course materials are not licensed here for redistribution;
check permissions before publishing copied course content. The demo questions
are newly written examples, not copied exercise sheets. No PDF is needed to
build or use the site.
