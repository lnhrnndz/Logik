# Logik I · Übungsblätter & Mock Exams

Small, German-language practice exam websites. Each generated exam is a **single
self-contained HTML file**: open it offline, send it to someone, or publish it
on GitHub Pages. No server, npm install, CDN, tracking, or runtime dependencies.

The four-question authoring template lives in `examples/template.json` and is
not published on the website. New exams can be authored one at a time in JSON
without changing the website code.

## Baumregeln cheat sheet

The overview links to **Baumregeln kompakt**, a German, standalone reference:
`web/baumregeln.html` → `site/baumregeln.html`. It contains only the AL α/β
and PL γ/δ rule tables from lecture 08, slide 7, and lecture 10, slide 4,
with direct biconditional rules, AB/EB conditions and source references.
Open it offline or use Print / Save as PDF: the quick reference is on the
first A4 page; the formal notation is a grey-background supplement on the
second. It is an unofficial study aid, not a statement about permitted exam materials.
Build it with the same command below; no course PDFs or external resources
are needed.

## Glossary

The overview also links to **Glossar · Logik I** (`site/glossar.html`), a
standalone German reference built from `web/glossar.json`. All terms,
definitions, notes and lecture/slide sources are rendered as escaped plain
text and remain readable without JavaScript. It covers lectures 01–11,
including PDF slides not shown in class: paraphrased study summaries rather
than official definitions, with some original pedagogical examples. No
original PDFs are required. Source lists such as `03:15, 17, 19; 10:19` remain
plain text, never links to private course files. Optional offline search covers
terms, definitions and sources, including German umlaut spellings (ä/ae,
ö/oe, ü/ue, ß/ss). Combine it with the topic selector; counts, an empty state
and a reset button make active filters visible. Print / PDF always includes
**all entries**, even with active filters, with repeated table headers on A4.
The page links back to the overview and Baumregeln; no external assets are needed.

The source is an array of sections with unique kebab-case `id`, `title`, an
optional nonempty `note`, and a nonempty `entries` array. Each entry requires
nonempty `term`, `definition` and `source` strings (e.g. `09:15–16`). The
builder validates the glossary before writing any output. Exam filenames
`glossar.json`, `baumregeln.json` and `index.json` are reserved.

## Original mock exams

- `exams/mock-01.json` → `site/mock-01.html`: a **30-minute** German short mock
  with nine automatically graded questions (18 points) and three written tasks
  assessed separately. Covers PL syntax, scope, formalization and tableaux,
  alongside AL consequence, subformulas, Polish notation and valuations.
  Includes worked solutions and source anchors for the course task patterns.
  Newly authored practice, not a sheet transcription or a full 90-minute exam;
  the automatic subtotal is not an official grade.

- `exams/mock-02.json` → `site/mock-02.html`: a **30-minute** mock covering
  foundations through **Aussagenlogik (AL) only**, with no predicate logic or
  quantifiers. Nine automatically graded questions (18 points) cover consequence,
  syntax, subformulas, Polish notation, valuations, equivalence, formalization,
  argument forms and knights/knaves. Three separately assessed written tasks
  practise a countervaluation, a truth table and an annotated AL tableau.
  Includes worked solutions; the automatic subtotal is not an official grade.

- `exams/mock-03.json` → `site/mock-03.html`: a new **20-minute** short
  mock with five automatically graded questions (10 points) and three written
  tasks. Covers PL syntax, scope, formula classification, consequence and
  valuations, plus written Polish notation, formalization and a PL tableau.
  Includes source-checked worked solutions; written work is assessed separately.

- `exams/mock-04.json` → `site/mock-04.html`: a **90-minute** full mock
  closely following all **15 exercise groups of Sheet 11**, with newly authored
  variants rather than a transcription. Its 30 cards retain the same formats:
  Kprim, subformula counting, four Polish-notation translations, four valuation
  groups, three symbol interpretations, eight formula classifications and two
  annotated PL tableau proofs. Includes source-checked worked solutions.
  The 100-point practice design separates **50 automatic points** from
  **50 written points for manual self-assessment**; the automatic subtotal is
  not a full exam grade, and the timing and weights are not an exam prediction.

- `exams/mock-05.json` → `site/mock-05.html`: a **30-minute** short
  mock following course-sheet task formats, with four automatically graded
  questions (8 points) and four written tasks. Kprim covers truth, consequence,
  argument forms and valuations; written work covers Polish notation, symbol
  interpretations, quantified formalization and a relational PL tableau.
  Includes source-checked worked solutions; written work is assessed separately,
  not included in the automatic subtotal.

- `exams/mock-06.json` → `site/mock-06.html`: a **45-minute** mock in
  the style of Sheet 11, with **15 cards instead of 30**. Ten automatically
  graded cards (22 points) cover knights/knaves, consequence, PL subformulas,
  valuations, arguments and formula classification. Five written cards cover
  subformula counting, two Polish-notation translations, symbol interpretation
  and a combined formalization/tableau proof. Includes source-checked worked
  solutions; written work is assessed separately, not in the automatic subtotal.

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
lists all `exams/*.json` files as cards, with duration (when provided),
question-type counts and automatic point totals. Course sheets (`sheet-*.json`)
and mock exams appear in separate sections, each in descending natural filename
order (e.g. sheet 11 before sheet 10). Titles follow `Logik I · Übungsblatt NN`
or `Logik I · Mock Exam NN`,
with duration and allowed aids shown separately when provided. Cards show only
a short description excerpt; detailed scoring and usage notes are collapsed on
the individual exam pages.

Send any generated exam HTML file on its own; recipients do not need Python or
the repository. Its optional **Übersicht** link works when `index.html` is beside
it, but the exam itself needs no other files. Print / PDF is also available,
but a PDF does not retain interactive grading.

The page defaults to Kprim grading and also supports explicit single-choice
and exact-match multiple-choice questions, written answers, optional solution
reveals, progress, restarting, and **local JSON result downloads**.
**Aufgabe auswerten** grades just that exercise; **Alles auswerten** grades the
whole exam. Written exercises remain unassessed self-checks. Editing an answer
clears only that exercise's feedback and the whole-exam total, not feedback on
other exercises or any saved graded snapshots within the current tab. Answers are deliberately not
persisted: reloading or closing the page loses the attempt. Download before
leaving. No answer data is transmitted automatically.

**Für KI kopieren** is hidden until the individual exercise (or the whole exam)
has been graded. It creates a ready-to-paste German prompt for that exercise only: its text and
options, your current answers, the answer key and score (or an explicit
unassessed label for written work), any included solution/source reference,
and your before/after notes. Other exercises and attempt history are excluded;
referenced PDFs are not attached. Paste the text into an AI chat to ask for
explanations or counterexamples. Review the included personal notes before
sharing. No API key, backend, or AI request is involved.

If clipboard access is unavailable (including some offline browser contexts),
the same text appears in a read-only box for manual copying. Editing an answer
hides the button until that exercise is graded again; editing notes does not
invalidate grading, and the next copy includes the updated notes.

The **Mit KI durchgehen** link next to the JSON download opens a floating help
panel without moving the toolbar or exam. Close it with **Schließen**, Escape,
or a click outside. **Prompt kopieren** copies the suggested review instructions;
if clipboard access fails, a read-only text box allows manual copying. The prompt
asks the AI to proceed in order and pause after each subtask with an incorrect
initial answer or correction, or any before/after note, until you ask questions
or say “Weiter”. Subtasks without errors or notes can be reviewed consecutively.
Initial answers remain distinct from corrections, and written work stays
unassessed. Attach the saved exam HTML alongside the JSON:
the result file contains answers and grading history, not question text or keys.

## Results → private learning log → next exam (manual)

1. Solve the chosen exam **individually**. Each question has two separately
   labelled optional notes: pre-grading reasoning/uncertainty/difficulty and
   post-grading reflection (enabled only after grading). Neither affects points.
   The first grading of an exercise locks only its pre-grading notes and enables
   its reflection. Grading the **whole exam** locks all remaining pre-grading
   notes, including blank questions.
2. Use **Ergebnisse als JSON herunterladen** to download answers, results and
   notes locally. Partial work can be exported even before grading. After
   grading, the export retains the first answers and score independently of
   subsequent changes; further gradings are corrections after feedback.
3. Provide the JSON explicitly to an agent. Keep it out of Git, `exams/` and
   `site/`: it can contain personal written answers and notes. Downloading does
   not contact an agent, upload anything, or update a profile.
4. Have the agent update the private, ignored
   `course-materials/learning-profile.md` only after reviewing the evidence.
   Cite exam ID, content version, question ID and submission number. Separate
   individual mock work from historical group work, initial answers from
   corrections, errors from omissions, and written work awaiting assessment.
   Notes provide context, not proof of competence. Do not reuse abandoned
   assessment conclusions or overwrite a concurrent fresh assessment.
5. **Only then**, with explicit authorization, prepare the next targeted exam.
   The blueprint constrains task families and course terminology; the private
   profile adjusts emphasis without losing broad coverage or periodic checks
   of strong topics. Exam relevance and personal difficulty are separate.
   Independently verify every key, explanation, proof and scoring rule; label
   adapted mocks separately from faithful course-sheet transcriptions.

There is no server, AI integration, profile import or automatic learning-log
update. Written solutions remain available as before, including intentional
omissions. Since written solutions can be opened immediately and keys are in
the HTML source, “first graded” records timing, not proof of unaided work.

### Attempt lifecycle and JSON schema v2

- Each fresh page/reset has a random attempt ID and start time. No localStorage,
  cookies or saved-attempt restoration is used, avoiding accidental version
  mixing. **Neu beginnen**, after confirmation, clears all answers, both kinds
  of notes, first submission and correction history in the tab and unlocks
  pre-grading notes. Previously downloaded files are not deleted. Reloading also
  starts over. The progress counter measures current choice completion only.
- `export_schema_version`, `exported_at` and `exam` identify the format, download
  time, stable exam `id`, title and `content_version`. The builder computes the
  version as SHA-256 of the entire canonical source JSON (sorted keys, compact
  separators, UTF-8). Prompt/key/scoring/metadata changes change the version;
  formatting-only JSON and UI-only changes do not. Keep exports of different
  versions/attempt IDs separate; no import/merge is implemented.
- `attempt.first_graded_submission` is `null` before **whole-exam** grading,
  then immutable. `subsequent_submissions` retains later whole-exam gradings.
  `question_submissions` separately retains every individual grading, containing
  only the selected exercise and its own point denominator. Each history has
  sequential submission numbers; `scope` distinguishes `exam` from `question`.
  Use scope, submission number and question ID when citing evidence.
- `locked_question_ids` lists exercises whose pre-grading notes are frozen;
  `notes_before_grading_locked` is true only when all exercises are locked.
  Each question records `first_graded_at` and a per-question `phase`: first
  grading, correction after feedback, or ungraded draft. A first whole-exam
  submission can contain corrections to individually graded exercises alongside
  first answers to untouched exercises. Use the **question's phase**, not the
  whole-exam phase, to distinguish these. First-grading notes lock even for blank
  answers. Written work remains unassessed even after a self-check.
- `current_draft` always reflects the live answers/notes and is explicitly
  **ungraded**, even when it happens to match the last submission. Its points
  are `null`, not stale scores. Graded snapshots retain their contemporaneous
  post-grading notes; later reflections appear in the current draft (and in
  subsequent snapshots if regraded). Editing notes does not clear feedback.
- Question entries contain stable `question_id`, `type`, blueprint
  `task_families` / `topics`, source, answer, `blank`, `complete`, grading mode,
  assessment status, available/awarded automatic points, and separate
  `notes_before_grading` / `notes_after_grading` strings (empty is allowed).
  Kprim answers are four booleans or explicit `null` blanks;
  `blank_judgments` lists zero-based blank positions. Single/multiple answers
  are zero-based selected indices (`[]` means no selection); written answers
  are text (`""` means blank; whitespace-only also counts as blank). A partly
  answered Kprim is not blank but is incomplete. Blank automatic answers can
  receive zero when graded; written answers always have `manual_review`,
  `unassessed` and `null` points, never a fabricated zero grade. Automatic
  totals exclude all written work, not just unanswered written work.

The export is an evidence handoff, not an official grade or competence diagnosis.
For precise question wording and option order, consult the matching exam JSON
and content version; keys are not copied into result files.

## Create the next exam

1. Copy `examples/template.json` to e.g. `exams/mock-03.json`.
2. Replace its title, description, and questions. Use original practice questions
   based on the course topics, verify each answer, and record source references.
   Student submissions may contain mistakes; use official solutions to check.
   Verify the entire solution method, notation, intermediate steps and rule
   annotations against official solutions, correction requirements and slides,
   not just the final answer. In tableaux, apply the course's α/β and AB/EB
   rules directly: no equivalence rewrites in place of rule applications,
   including for negated quantifiers; double negation is an α step. Follow the
   official proof setup (e.g. the negated conditional marked NdF in solution 11,
   tasks 14–15) and record the relevant sources. See the
   [proof conventions](docs/exam-blueprint.md#beweise).
   Match the course's wording, formal address and scope of instructions, not
   just its topics. Personal weaknesses may guide task selection, but must not
   appear as tailored warnings, prohibitions or hints in exam text. Keep such
   feedback in solutions or review notes; retain genuine course requirements
   such as explaining tableau lines and rules. Check every prompt against a
   comparable original task; see the [wording policy](docs/exam-blueprint.md#kursnahe-aufgabenformulierungen).
3. Run the tests and builder. Share the matching `site/mock-NN.html`.

Keep introductions short: at most two sentences / 40 words in `description`,
and under 100 words in the expanded introduction (excluding title and controls).
Do not repeat shared scoring rules. Optional `duration_minutes` (positive integer),
`aids` (text) and `conventions` (text) provide metadata and a collapsed conventions
section; task counts and automatic totals are calculated. Keep the reload-loss
warning visible and details collapsed. Check desktop and mobile layouts.
See [the authoring rules](docs/exam-blueprint.md#kurze-einleitungen-auf-aufgabenseiten)
for the full presentation policy.

All content is **plain text**, not HTML or Markdown. Unicode logical symbols
(`¬ ∧ ∨ → ↔ ∀ ∃`) and newlines work without a math rendering service.

### Question format

```json
{
  "title": "Logik I · Mock Exam 01",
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

- Give each exam a stable `id` (e.g. `mock-01`), and never reuse it for a
  different exam. Every question needs a unique stable text `id` and `prompt`;
  do not renumber IDs when reordering questions. The builder computes the
  content version automatically. Legacy inputs without an exam ID use the
  content hash as identity, so add an explicit ID before distributing an exam.
- Add `task_families` and `topics` as nonempty arrays of identifiers from
  `docs/exam-blueprint.md` (e.g. `["F01-consequence"]`, `["T-entailment"]`).
  Mixed questions may have several entries. All included exams carry these
  fields; older third-party inputs may omit them (exported as empty arrays,
  not guessed from the question format).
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
For a repeatable real-browser offline/download check, with Firefox installed:

```sh
python3 scripts/check_browser.py
```

This optional standard-library script uses Firefox's built-in Marionette
protocol (no Selenium or driver install), a disposable profile, synthetic
answers/notes and actual file downloads. It removes its temporary files and
never uses the private learning log. It checks both course sheets, note locking,
first submissions/corrections, reset/reload, and export before/after grading.
It also checks glossary search, umlaut spellings, clearing, topics, empty state,
reset, desktop/mobile overflow and A4 printing with active filters (including
computed print CSS that restores every glossary row).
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
documents, not automatic tracking. Result export and per-question before/after
notes support the manual workflow above; automatic learning-log updates are
intentionally not implemented.

Keep PDFs, students' names/grades, and private submissions out of question data
and Git. The original course materials are not licensed here for redistribution;
check permissions before publishing copied course content. The template questions
are newly written examples, not copied exercise sheets. No PDF is needed to
build or use the site.
