const { test } = require('node:test');
const assert = require('node:assert/strict');
const { scoreQuestion, createAttempt, formatQuestionForAI } = require('../web/app.js');

test('single choice: correct, incorrect and unanswered', () => {
  const q = { type: 'single', correct: [1], points: 2 };
  assert.equal(scoreQuestion(q, [1]), 2);
  assert.equal(scoreQuestion(q, [0]), 0);
  assert.equal(scoreQuestion(q, []), 0);
});

test('multiple choice needs the exact set, independent of order', () => {
  const q = { type: 'multiple', correct: [0, 2], points: 3 };
  assert.equal(scoreQuestion(q, [2, 0]), 3);
  assert.equal(scoreQuestion(q, [0]), 0);
  assert.equal(scoreQuestion(q, [0, 1, 2]), 0);
  assert.equal(scoreQuestion(q, []), 0);
});

test('Kprim is default: four correct full, three half, otherwise zero', () => {
  const q = { correct: [true, false, true, false], points: 4 };
  assert.equal(scoreQuestion(q, [true, false, true, false]), 4);
  assert.equal(scoreQuestion(q, [true, false, false, false]), 2);
  assert.equal(scoreQuestion(q, [false, false, false, false]), 0);
  assert.equal(scoreQuestion(q, [false, true, false, false]), 0);
  assert.equal(scoreQuestion(q, [false, true, false, true]), 0);
});

test('Kprim blank statements are incorrect, not false judgments', () => {
  const q = { type: 'kprim', correct: [false, false, false, false] };
  assert.equal(scoreQuestion(q, []), 0);
  assert.equal(scoreQuestion(q, [null, null, null, null]), 0);
  assert.equal(scoreQuestion(q, [false, false, false, null]), 0.5);
  assert.equal(scoreQuestion(q, [false, false, false, false]), 1);
});

test('Kprim scoring for every key and every answered/blank combination', () => {
  for (let key = 0; key < 16; key++) {
    const correct = Array.from({ length: 4 }, (_, i) => Boolean(key & (1 << i)));
    for (let state = 0; state < 81; state++) {
      let remaining = state;
      const selected = correct.map(() => {
        const answer = [null, false, true][remaining % 3];
        remaining = Math.floor(remaining / 3);
        return answer;
      });
      const count = selected.reduce((sum, answer, i) => sum + (answer === correct[i] ? 1 : 0), 0);
      assert.equal(scoreQuestion({ correct, points: 2 }, selected),
        count === 4 ? 2 : count === 3 ? 1 : 0);
    }
  }
});

const exam = {
  id: 'test-exam', title: 'Test', content_version: 'sha256:test-content',
  questions: [
    { id: 'k', task_families: ['F01-consequence'], topics: ['T-entailment'],
      options: ['A', 'B', 'C', 'D'], correct: [true, false, true, false], points: 4 },
    { id: 's', type: 'single', correct: [0], points: 2 },
    { id: 'm', type: 'multiple', correct: [0, 2] },
    { id: 'w', type: 'open', prompt: 'Beweis' }
  ]
};
const start = () => createAttempt(exam, 'attempt-one', '2026-01-01T00:00:00Z');

test('export schema, stable metadata, ungraded partial draft and explicit blanks', () => {
  const result = start().export({ k: { answer: [true, null, null, false] } }, 'later');
  assert.equal(result.export_schema_version, 2);
  assert.deepEqual(result.exam, { id: exam.id, title: exam.title, content_version: exam.content_version });
  assert.equal(result.attempt.id, 'attempt-one');
  assert.equal(result.attempt.first_graded_submission, null);
  assert.deepEqual(result.attempt.subsequent_submissions, []);
  assert.equal(result.attempt.notes_before_grading_locked, false);
  const [k, s, m, w] = result.attempt.current_draft.questions;
  assert.deepEqual(k.task_families, ['F01-consequence']);
  assert.deepEqual(k.topics, ['T-entailment']);
  assert.equal(k.question_id, 'k');
  assert.deepEqual(k.answer, [true, null, null, false]);
  assert.deepEqual(k.blank_judgments, [1, 2]);
  assert.equal(k.blank, false);
  assert.equal(k.complete, false);
  assert.equal(k.points_awarded, null);
  assert.equal(k.assessment_status, 'not_graded');
  for (const q of [s, m, w]) assert.equal(q.blank, true);
  assert.deepEqual(s.answer, []);
  assert.equal(w.answer, '');
  assert.equal(w.grading_mode, 'manual_review');
  assert.equal(w.assessment_status, 'unassessed');
  assert.equal(w.points_available, null);
});

test('blank graded judgments, optional notes and written answers never earn invented marks', () => {
  const attempt = start();
  const submission = attempt.grade({
    k: { answer: [true, false, true, null] },
    w: { answer: 'Ein schriftlicher Beweis.' }
  }, 'first');
  assert.equal(submission.questions[0].points_awarded, 2);
  assert.equal(submission.questions[1].points_awarded, 0);
  assert.equal(submission.questions[2].points_awarded, 0);
  const w = submission.questions[3];
  assert.equal(w.blank, false);
  assert.equal(w.points_awarded, null);
  assert.equal(w.points_available, null);
  assert.equal(w.assessment_status, 'unassessed');
  assert.equal(submission.automatic_points_awarded, 2);
  assert.equal(submission.automatic_points_available, 7);
  assert.equal(submission.manual_review_count, 1);
  assert.ok(submission.questions.every(q => q.notes_before_grading === '' && q.notes_after_grading === ''));
});

test('first answers and pre-feedback notes stay frozen across edits, exports and corrections', () => {
  const attempt = start();
  const draft = { k: { answer: [true, false, true, null], before: 'Unsicher', after: '' } };
  const first = attempt.grade(draft, 'first');
  first.questions[0].answer[0] = false; // Callers cannot mutate retained state.
  draft.k.answer[3] = false;
  draft.k.before = 'Darf nicht überschreiben';
  draft.k.after = 'Jetzt verstanden';
  const interim = attempt.export(draft, 'edited');
  assert.equal(interim.attempt.current_draft.questions[0].points_awarded, null);
  assert.equal(interim.attempt.current_draft.questions[0].notes_before_grading, 'Unsicher');
  attempt.grade(draft, 'second');
  draft.k.answer[0] = false;
  attempt.grade(draft, 'third');
  const out = attempt.export(draft, 'export');
  assert.equal(out.attempt.notes_before_grading_locked, true);
  const initial = out.attempt.first_graded_submission;
  assert.equal(initial.phase, 'first_graded_submission');
  assert.deepEqual(initial.questions[0].answer, [true, false, true, null]);
  assert.equal(initial.questions[0].points_awarded, 2);
  assert.equal(initial.questions[0].notes_after_grading, '');
  const corrections = out.attempt.subsequent_submissions;
  assert.equal(corrections.length, 2);
  assert.equal(corrections[0].submission_number, 2);
  assert.equal(corrections[0].phase, 'correction_after_feedback');
  assert.equal(corrections[0].questions[0].points_awarded, 4);
  assert.equal(corrections[0].questions[0].notes_before_grading, 'Unsicher');
  assert.equal(corrections[0].questions[0].notes_after_grading, 'Jetzt verstanden');
  out.attempt.first_graded_submission.questions[0].answer[0] = false;
  assert.equal(attempt.export(draft, 'again').attempt.first_graded_submission.questions[0].answer[0], true);
});

test('new attempt after reset has no notes, answers, history or version leakage', () => {
  const previous = start();
  previous.grade({ w: { answer: 'Alt', before: 'Vorher', after: 'Nachher' } }, 'first');
  const next = createAttempt({ ...exam, content_version: 'sha256:new' }, 'attempt-two', 'new-start');
  const out = next.export({}, 'now');
  assert.equal(out.exam.content_version, 'sha256:new');
  assert.equal(out.attempt.id, 'attempt-two');
  assert.equal(out.attempt.notes_before_grading_locked, false);
  assert.equal(out.attempt.first_graded_submission, null);
  assert.deepEqual(out.attempt.subsequent_submissions, []);
  assert.ok(out.attempt.current_draft.questions.every(q => q.blank && q.notes_before_grading === '' && q.notes_after_grading === ''));
  assert.equal(previous.export({}, 'now').attempt.first_graded_submission.questions[3].answer, 'Alt');
});

test('individual grading isolates scores, notes and first-feedback history', () => {
  const attempt = start();
  const draft = { k: { answer: [true, false, true, null], before: 'First' },
    s: { answer: [0], before: 'Still editable' } };
  const first = attempt.grade(draft, 'same-time', 'k');
  assert.equal(first.scope, 'question');
  assert.equal(first.questions.length, 1);
  assert.equal(first.automatic_points_awarded, 2);
  assert.equal(first.automatic_points_available, 4);
  first.questions[0].answer[0] = false;
  draft.k.answer[3] = false;
  draft.k.before = 'Cannot replace';
  draft.s.before = 'Updated before feedback';
  const out = attempt.export(draft, 'now').attempt;
  assert.equal(out.first_graded_submission, null);
  assert.equal(out.notes_before_grading_locked, false);
  assert.deepEqual(out.locked_question_ids, ['k']);
  assert.deepEqual(out.question_submissions[0].questions[0].answer, [true, false, true, null]);
  assert.equal(out.current_draft.questions[0].notes_before_grading, 'First');
  assert.equal(out.current_draft.questions[1].notes_before_grading, 'Updated before feedback');
  assert.equal(out.current_draft.questions[1].first_graded_at, null);
  assert.equal(out.current_draft.questions[1].points_awarded, null);
  // Even identical timestamps must not confuse first grading with corrections.
  const correction = attempt.grade(draft, 'same-time', 'k');
  assert.equal(correction.phase, 'correction_after_feedback');
  assert.equal(correction.questions[0].phase, 'correction_after_feedback');
  assert.equal(correction.automatic_points_awarded, 4);
  const whole = attempt.grade(draft, 'whole');
  assert.equal(whole.scope, 'exam');
  assert.equal(whole.questions[0].phase, 'correction_after_feedback');
  assert.equal(whole.questions[1].phase, 'first_graded_submission');
  assert.equal(whole.questions[0].first_graded_at, 'same-time');
  assert.equal(whole.questions[1].first_graded_at, 'whole');
  assert.equal(attempt.export(draft, 'now').attempt.notes_before_grading_locked, true);
});

test('individual grading after whole grading is a correction; written work stays unassessed', () => {
  const attempt = start();
  attempt.grade({}, 'whole');
  const written = attempt.grade({ w: { answer: 'Proof' } }, 'later', 'w');
  assert.equal(written.phase, 'correction_after_feedback');
  assert.equal(written.questions[0].assessment_status, 'unassessed');
  assert.equal(written.questions[0].points_awarded, null);
  assert.equal(written.automatic_points_available, 0);
  assert.equal(written.manual_review_count, 1);
  assert.throws(() => attempt.grade({}, 'bad', 'missing'), /Unknown question/);
  const out = attempt.export({}, 'now').attempt;
  assert.equal(out.question_submissions.length, 1);
  out.question_submissions[0].questions[0].answer = 'Mutated';
  assert.equal(attempt.export({}, 'now').attempt.question_submissions[0].questions[0].answer, 'Proof');
  assert.deepEqual(start().export({}, 'reset').attempt.question_submissions, []);
});

// Minimal DOM double exercises event wiring without runtime dependencies.
test('UI grades independently, copies one exercise, supports whole grading and reset', async () => {
  const nodes = [];
  function node(tag) {
    const classes = new Set();
    const n = { tag, children: [], value: '', checked: false, readOnly: false,
      hidden: false, disabled: false, listeners: {},
      append(...children) { this.children.push(...children); },
      setAttribute() {}, focus() {}, select() { this.selected = true; },
      addEventListener(type, fn) { this.listeners[type] = fn; },
      fire(type, target = this) { return this.listeners[type]?.({ target, preventDefault() {} }); },
      classList: {
        remove(...names) { names.forEach(name => classes.delete(name)); },
        toggle(name, on) { if (on) classes.add(name); else classes.delete(name); }
      }
    };
    nodes.push(n);
    return n;
  }
  const ids = Object.fromEntries(['exam-data', 'exam', 'result', 'questions', 'title',
    'description', 'progress', 'attempt-status', 'restart', 'download-results', 'print',
    'copy-export-prompt', 'copy-export-prompt-status', 'copy-export-prompt-fallback',
    'export-help-prompt']
    .map(id => [id, node('div')]));
  ids['exam-data'].textContent = JSON.stringify({ ...exam, questions: [
    { id: 'a', type: 'single', prompt: 'A?', options: ['Yes', 'No'], correct: [0], solution: 'A' },
    { id: 'b', type: 'single', prompt: 'B?', options: ['Yes', 'No'], correct: [1], solution: 'B' },
    { id: 'w', type: 'open', prompt: 'Proof' }
  ] });
  ids.exam.reset = () => nodes.forEach(n => { n.value = ''; n.checked = false; });
  const copied = [];
  const clipboard = { writeText: async text => { copied.push(text); } };
  require('node:vm').runInNewContext(require('node:fs').readFileSync(
    require.resolve('../web/app.js'), 'utf8'), {
    document: { getElementById: id => ids[id], createElement: node },
    crypto: require('node:crypto').webcrypto, window: { confirm: () => true },
    navigator: { clipboard }
  });
  const prompt = require('node:fs').readFileSync(
    require.resolve('../web/template.html'), 'utf8').match(
    /<blockquote id="export-help-prompt">([\s\S]*?)<\/blockquote>/)[1];
  assert.match(prompt, /nach jeder Teilaufgabe an/);
  assert.match(prompt, /erste Abgabe oder eine spätere Korrektur falsch/);
  assert.match(prompt, /Vorab- oder Nachher-Notiz/);
  assert.match(prompt, /offene Aufgaben sind noch\s+nicht bewertet/);
  ids['export-help-prompt'].textContent = prompt;
  await ids['copy-export-prompt'].fire('click');
  assert.equal(copied.pop(), prompt.replace(/\s+/g, ' ').trim());
  assert.match(ids['copy-export-prompt-status'].textContent, /kopiert/);
  assert.equal(ids['copy-export-prompt-fallback'].hidden, true);
  const writeText = clipboard.writeText;
  for (const unavailable of [async () => { throw new Error('Clipboard blocked'); }, undefined]) {
    clipboard.writeText = unavailable;
    await ids['copy-export-prompt'].fire('click');
    assert.equal(ids['copy-export-prompt-fallback'].hidden, false);
    assert.equal(ids['copy-export-prompt-fallback'].selected, true);
    assert.equal(ids['copy-export-prompt-fallback'].value, prompt.replace(/\s+/g, ' ').trim());
    assert.match(ids['copy-export-prompt-status'].textContent, /auswählen und kopieren/);
  }
  clipboard.writeText = writeText;
  const [a, b, w] = ids.questions.children;
  const feedback = card => card.children.find(n => n.className === 'feedback');
  const solution = card => card.children.find(n => n.tag === 'details');
  const before = card => card.children.find(n => n.id?.startsWith('notes-before'));
  const after = card => card.children.find(n => n.id?.startsWith('notes-after'));
  const button = card => card.children.find(n => n.tag === 'button');
  const answer = card => card.children.find(n => n.className === 'option').children[0];
  const copyButton = card => card.children.find(n => n.textContent === 'Für KI kopieren');
  const fallback = card => card.children.find(n => n.tag === 'textarea' && n.rows === 8);
  for (const card of [a, b, w]) {
    assert.equal(copyButton(card).disabled, true);
    assert.equal(copyButton(card).hidden, true);
  }
  assert.equal(button(a).type, 'button');
  answer(a).checked = true;
  button(a).fire('click');
  assert.equal(feedback(a).hidden, false);
  assert.equal(copyButton(a).disabled, false);
  assert.equal(copyButton(a).hidden, false);
  assert.equal(copyButton(b).disabled, true);
  assert.equal(copyButton(b).hidden, true);
  assert.equal(copyButton(w).hidden, true);
  await copyButton(a).fire('click');
  assert.equal(copied.length, 1);
  assert.match(copied[0], /A\?/);
  assert.doesNotMatch(copied[0], /B\?/);
  clipboard.writeText = async () => { throw new Error('Clipboard blocked'); };
  await copyButton(a).fire('click');
  assert.equal(fallback(a).hidden, false);
  assert.equal(fallback(a).selected, true);
  assert.equal(fallback(a).value, copied[0]);
  after(a).value = 'Updated reflection';
  ids.exam.fire('input', after(a));
  assert.equal(fallback(a).hidden, true);
  assert.equal(copyButton(a).disabled, false);
  delete clipboard.writeText;
  await copyButton(a).fire('click');
  assert.match(fallback(a).value, /Updated reflection/);
  assert.equal(fallback(a).hidden, false);
  assert.match(feedback(a).textContent, /1 \/ 1 Punkte/);
  assert.equal(solution(a).hidden, false);
  assert.equal(before(a).readOnly, true);
  assert.equal(after(a).disabled, false);
  assert.equal(before(b).readOnly, false);
  assert.equal(after(b).disabled, true);
  assert.equal(feedback(b).hidden, true);
  assert.equal(solution(b).hidden, true);
  ids.exam.fire('input', answer(b));
  assert.equal(feedback(a).hidden, false);
  button(b).fire('click');
  ids.exam.fire('input', before(a));
  assert.equal(feedback(a).hidden, false);
  ids.exam.fire('input', answer(a));
  assert.equal(feedback(a).hidden, true);
  assert.equal(solution(a).hidden, true);
  assert.equal(copyButton(a).disabled, true);
  assert.equal(copyButton(a).hidden, true);
  assert.equal(copyButton(b).hidden, false);
  assert.equal(fallback(a).hidden, true);
  assert.equal(feedback(b).hidden, false);
  ids.exam.fire('submit');
  assert.equal(ids.result.hidden, false);
  for (const card of [a, b, w]) {
    assert.equal(copyButton(card).hidden, false);
    assert.equal(copyButton(card).disabled, false);
  }
  assert.equal(feedback(a).hidden, false);
  assert.equal(before(w).readOnly, true);
  assert.match(feedback(w).textContent, /keine automatische Bewertung/);
  ids.exam.fire('input', answer(a));
  assert.equal(ids.result.hidden, true);
  assert.equal(feedback(b).hidden, false);
  ids.restart.fire('click');
  for (const card of [a, b, w]) {
    assert.equal(before(card).readOnly, false);
    assert.equal(after(card).disabled, true);
    assert.equal(feedback(card).hidden, true);
    assert.equal(copyButton(card).disabled, true);
    assert.equal(copyButton(card).hidden, true);
  }
});

test('AI export includes only one exercise with judgments, notes and source', () => {
  const question = { id: 'only', prompt: 'Which statements?',
    options: ['First', 'Second', 'Third', 'Fourth'], correct: [true, false, true, false],
    solution: 'Because logic.', source: 'local.pdf', points: 2 };
  const text = formatQuestionForAI({ title: 'Logic', questions: [{ prompt: 'PRIVATE OTHER' }] },
    question, { answer: [true, true, null, false], before: 'My reasoning', after: 'My reflection' });
  assert.match(text, /Meine Antwort: richtig \(\+\); Lösungsschlüssel: falsch \(−\); abweichend/);
  assert.match(text, /Meine Antwort: unbeantwortet/);
  assert.match(text, /Punkte: 0 \/ 2/);
  for (const included of ['Which statements?', 'Because logic.', 'local.pdf', 'My reasoning', 'My reflection']) {
    assert.ok(text.includes(included));
  }
  assert.doesNotMatch(text, /PRIVATE OTHER/);
  assert.match(text, /Halte nach jeder Aufgabe an und warte auf meine Fragen oder mein „Weiter“/);
});

test('AI export handles selection questions and unassessed written answers', () => {
  for (const type of ['single', 'multiple']) {
    const text = formatQuestionForAI({ title: 'Logic' }, {
      id: 'choice', type, prompt: 'Choose', options: ['Yes', 'No'], correct: [0]
    }, { answer: [] });
    assert.match(text, /Meine Antwort: nicht ausgewählt; Lösungsschlüssel: auszuwählen; abweichend/);
    assert.match(text, /Punkte: 0 \/ 1/);
  }
  const text = formatQuestionForAI({ title: 'Logic' }, {
    id: 'written', type: 'open', prompt: 'Prove it'
  }, { answer: 'My proof' });
  assert.match(text, /Meine Antwort: My proof/);
  assert.match(text, /nicht automatisch bewertet/);
  assert.match(text, /keine hinterlegt/);
  assert.doesNotMatch(text, /Punkte:/);
});

test('points default to one and support fractional values', () => {
  assert.equal(scoreQuestion({ type: 'single', correct: [0] }, [0]), 1);
  assert.equal(scoreQuestion({ type: 'single', correct: [0], points: 0.5 }, [0]), 0.5);
});
