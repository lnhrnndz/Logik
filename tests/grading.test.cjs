const { test } = require('node:test');
const assert = require('node:assert/strict');
const { scoreQuestion } = require('../web/app.js');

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

test('points default to one and support fractional values', () => {
  assert.equal(scoreQuestion({ type: 'single', correct: [0] }, [0]), 1);
  assert.equal(scoreQuestion({ type: 'single', correct: [0], points: 0.5 }, [0]), 0.5);
});
