const { test } = require('node:test');
const assert = require('node:assert/strict');
const { scoreQuestion } = require('../web/app.js');

test('single choice: correct, incorrect and unanswered', () => {
  const q = { correct: [1], points: 2 };
  assert.equal(scoreQuestion(q, [1]), 2);
  assert.equal(scoreQuestion(q, [0]), 0);
  assert.equal(scoreQuestion(q, []), 0);
});

test('multiple choice needs the exact set, independent of order', () => {
  const q = { correct: [0, 2], points: 3 };
  assert.equal(scoreQuestion(q, [2, 0]), 3);
  assert.equal(scoreQuestion(q, [0]), 0);
  assert.equal(scoreQuestion(q, [0, 1, 2]), 0);
  assert.equal(scoreQuestion(q, []), 0);
});

test('points default to one and support fractional values', () => {
  assert.equal(scoreQuestion({ correct: [0] }, [0]), 1);
  assert.equal(scoreQuestion({ correct: [0], points: 0.5 }, [0]), 0.5);
});
