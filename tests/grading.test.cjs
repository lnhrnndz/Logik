const { test } = require('node:test');
const assert = require('node:assert/strict');
const { scoreQuestion, createAttempt } = require('../web/app.js');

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
  assert.equal(result.export_schema_version, 1);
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

test('points default to one and support fractional values', () => {
  assert.equal(scoreQuestion({ type: 'single', correct: [0] }, [0]), 1);
  assert.equal(scoreQuestion({ type: 'single', correct: [0], points: 0.5 }, [0]), 0.5);
});
