# Logik I · Probeklausuren

Small, German-language practice exam websites. Each generated exam is a **single
self-contained HTML file**: open it offline, send it to someone, or publish it
on GitHub Pages. No server, npm install, CDN, tracking, or runtime dependencies.

The included `exams/template.json` is a four-question **framework demo**, not the
first complete mock exam. Future exams can be authored one at a time in JSON
without changing the website code.

## Transcribed course sheets

- `exams/sheet-10.json` → `site/sheet-10.html`: exercise sheet 10, including
  twelve-option selection questions, Kprim, formalizations, Beth-proof tasks,
  and formula classification.
- `exams/sheet-11.json` → `site/sheet-11.html`: exercise sheet 11, including
  Kprim, Polish notation, valuations, interpretations, classification, and
  tableau-proof tasks.

These are faithful text transcriptions of the supplied sheets, **not newly
invented mock exams**. Original exercise numbers are retained in the prompts;
website card numbers simply count the separate subparts. Options and official
keys keep their original order. The penguin comic's text is transcribed rather
than embedding its image. PDF layout is not reproduced. Source references name
local PDFs, but those files are not needed or included in the website.

Original four-statement selection groups use true/false Kprim controls; larger
selection sets and classification rows retain explicit multiple/single choice.
Written answers remain open. Optional written solutions may be omitted; the
page says when none is included. Each sheet's description explains point
allocations and any omissions. Automatic totals exclude written work and must
not be mistaken for the original sheet's 100-point grade.

## Build and use

Requires Python 3.10+ (standard library only):

```sh
python3 scripts/build.py
```

Open `site/index.html` directly in a browser: the German overview automatically
lists all `exams/*.json` files as cards, with question-type counts and automatic
point totals. Course sheets and future exams appear first, in natural filename
order; `template.json` is shown separately as a demo. Cards show only a short
description excerpt; full scoring notes remain on the individual exam pages.

Send any generated exam HTML file on its own; recipients do not need Python or
the repository. Its optional **Übersicht** link works when `index.html` is beside
it, but the exam itself needs no other files. Print / PDF is also available,
but a PDF does not retain interactive grading.

The page defaults to Kprim grading and also supports explicit single-choice
and exact-match multiple-choice questions, written answers,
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
      "type": "kprim",
      "prompt": "Beurteile für jede Formel: Ist sie eine Tautologie?",
      "options": ["p ∨ ¬p", "p ∧ ¬p", "p → p", "p ∧ q"],
      "correct": [true, false, true, false],
      "points": 2,
      "solution": "p oder seine Negation ist bei jeder Bewertung wahr.",
      "source": "Eigene Aufgabe; Thema: AL, Tautologien."
    }
  ]
}
```

- Every question needs a unique text `id` and `prompt`.
- `kprim` is the **default when `type` is omitted**: exactly four statements in
  `options`, with four JSON booleans in `correct`, in the same order. Each
  statement has explicit true/false radio buttons; leaving one blank is not
  equivalent to answering false. All-true and all-false keys are supported.
- Explicit `single`: exactly one correct option. Explicit `multiple`: one or
  more correct options. These retain exact-match grading and use **zero-based
  option indices** in `correct`, not booleans. For a question with no true
  options, add a “Keine der genannten Antworten” option instead of an empty key.
- `options`: distinct nonempty strings (exactly four for Kprim, at least two
  for other choice types).
- `points`: positive finite number, defaults to 1.
- `open`: written question, **not automatically graded**. Omit `options`,
  `correct`, and `points`. `solution` is optional; omit it if unavailable.
- `solution` and `source` are optional text fields on all question types.

Kprim scoring: **4 correct judgments = full points; 3 = half; 0–2 = zero**.
Blank statements count as incorrect judgments, so three correct answers and one
blank still earn half points. Progress counts a Kprim question as complete only
when all four statements have an answer. There are no penalties.
Explicit single/multiple questions still award full points only for the exact
correct selection, otherwise zero. Written questions are excluded from the
score denominator. Lecture 11, p. 4, confirms this Kprim credit rule for the
course exam. The website's blank-answer handling and exact-match scoring for
single/multiple choice are still practice rules, not a complete verified
examination rubric; its partial totals are not official exam grades.
Solutions for written questions can be revealed immediately; choice answer keys
and explanations appear after grading. Keys are embedded in the HTML, so this
is for self-study, not secure assessment.

## GitHub Pages

1. Push the code to GitHub when ready (nothing is pushed automatically locally).
2. In the repository's **Settings → Pages → Build and deployment**, choose
   **GitHub Actions** as the source.
3. The included workflow tests and builds on pushes to `main`, then publishes
   **only `site/`**. Pull requests run the checks without deploying.

Once GitHub Pages is enabled and a deployment succeeds, the overview is at
**https://lnhrnndz.github.io/Logik/**. Generated pages use relative links and work
both under `/Logik/` and when opened locally with `file://`. The workflow builds
from a fresh checkout, so local PDFs cannot enter its artifact.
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
- `tests/`: builder/data validation, Kprim, and exact-set grading tests.
- `docs/course-inventory.md`: cleanup report and likely missing sources.
- `docs/exam-blueprint.md`: evidence-based question families and exam guidance.
- `course-materials/learning-profile.md`: **private, ignored** learning evidence
  and practice priorities; collaborative answers do not establish individual mastery.
- `course-materials/`: **ignored local PDFs and cleanup manifest**.

The blueprint guides which task formats to practise; the private profile adjusts
emphasis while retaining broad coverage and retention checks. They are planning
documents, not automatic tracking. Result export, per-question before/after notes,
and automatic learning-log updates are planned but not implemented yet.

Keep PDFs, students' names/grades, and private submissions out of question data
and Git. The original course materials are not licensed here for redistribution;
check permissions before publishing copied course content. The demo questions
are newly written examples, not copied exercise sheets. No PDF is needed to
build or use the site.
