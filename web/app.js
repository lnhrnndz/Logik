/* No modules, fetches, storage, or external resources: works via file:// too. */
(function () {
  'use strict';

  function scoreQuestion(question, selected) {
    const expected = question.correct;
    const actual = new Set(selected);
    return actual.size === expected.length && expected.every(index => actual.has(index))
      ? (question.points ?? 1) : 0;
  }

  // Expose only the pure grading function to Node's built-in test runner.
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { scoreQuestion };
    return;
  }

  const exam = JSON.parse(document.getElementById('exam-data').textContent);
  const form = document.getElementById('exam');
  const result = document.getElementById('result');
  const questions = document.getElementById('questions');
  const records = [];
  let graded = false;

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  document.title = exam.title;
  document.getElementById('title').textContent = exam.title;
  document.getElementById('description').textContent = exam.description || '';

  exam.questions.forEach((q, index) => {
    const card = element('fieldset', undefined, 'question');
    card.append(element('legend', `Aufgabe ${index + 1}`));
    const kind = q.type === 'open' ? 'Offene Aufgabe · Selbstkontrolle'
      : `${q.type === 'single' ? 'Einzelauswahl' : 'Mehrfachauswahl'} · ${q.points ?? 1} Punkte`;
    card.append(element('p', kind, 'muted'));
    card.append(element('p', q.prompt, 'prompt'));
    const inputs = [];
    const labels = [];
    let textarea;
    if (q.type === 'open') {
      textarea = element('textarea');
      textarea.id = `written-${index}`;
      textarea.rows = 5;
      const label = element('label', 'Deine Antwort (freiwillig)');
      label.htmlFor = textarea.id;
      card.append(label, textarea);
    } else {
      q.options.forEach((option, optionIndex) => {
        const label = element('label', undefined, 'option');
        const input = element('input');
        input.type = q.type === 'single' ? 'radio' : 'checkbox';
        input.name = `question-${index}`;
        input.value = String(optionIndex);
        label.append(input, element('span', option));
        card.append(label);
        inputs.push(input);
        labels.push(label);
      });
    }
    const feedback = element('p', '', 'feedback');
    feedback.hidden = true;
    card.append(feedback);
    // Written solutions are available immediately; MC explanations only after grading.
    let solution;
    if (q.solution) {
      solution = element('details');
      solution.append(element('summary', 'Lösung anzeigen'), element('p', q.solution, 'solution'));
      solution.hidden = q.type !== 'open';
      card.append(solution);
    } else if (q.type === 'open') {
      card.append(element('p', 'Für diese Aufgabe ist keine Musterlösung hinterlegt.', 'muted'));
    }
    if (q.source) card.append(element('p', `Bezug: ${q.source}`, 'source'));
    questions.append(card);
    records.push({ q, card, inputs, labels, feedback, solution, textarea });
  });

  function updateProgress() {
    const mc = records.filter(record => record.q.type !== 'open');
    const answered = mc.filter(record => record.inputs.some(input => input.checked)).length;
    document.getElementById('progress').textContent = `${answered} / ${mc.length} Auswahlaufgaben beantwortet`;
  }

  function clearGrading() {
    graded = false;
    result.hidden = true;
    records.forEach(record => {
      record.card.classList.remove('correct', 'incorrect');
      record.feedback.hidden = true;
      record.labels.forEach(label => label.classList.remove('answer-key'));
      if (record.solution && record.q.type !== 'open') {
        record.solution.hidden = true;
        record.solution.open = false;
      }
    });
  }

  form.addEventListener('change', () => {
    if (graded) clearGrading();
    updateProgress();
  });

  form.addEventListener('submit', event => {
    event.preventDefault();
    let earned = 0;
    let possible = 0;
    let unanswered = 0;
    records.forEach(record => {
      const { q, card, inputs, labels, feedback, solution } = record;
      if (q.type === 'open') return;
      const selected = inputs.flatMap((input, index) => input.checked ? [index] : []);
      const points = scoreQuestion(q, selected);
      const max = q.points ?? 1;
      earned += points;
      possible += max;
      if (!selected.length) unanswered++;
      card.classList.toggle('correct', points === max);
      card.classList.toggle('incorrect', points !== max);
      feedback.textContent = `${selected.length ? (points ? 'Richtig' : 'Nicht richtig') : 'Nicht beantwortet'}: `
        + `${points} / ${max} Punkte. Richtige Antwort${q.correct.length > 1 ? 'en' : ''}: `
        + q.correct.map(index => q.options[index]).join('; ');
      feedback.hidden = false;
      labels.forEach((label, index) => label.classList.toggle('answer-key', q.correct.includes(index)));
      if (solution) solution.hidden = false;
    });
    const openCount = records.filter(record => record.q.type === 'open').length;
    result.textContent = possible
      ? `${earned} / ${possible} Punkte (${Math.round(100 * earned / possible)} %). `
        + `${unanswered} Auswahlaufgaben unbeantwortet (0 Punkte). `
      : 'Keine automatisch bewertbaren Aufgaben. ';
    result.textContent += `${openCount} offene Aufgaben zur Selbstkontrolle; nicht in der Punktzahl enthalten.`;
    result.hidden = false;
    graded = true;
    result.focus();
  });

  document.getElementById('restart').addEventListener('click', () => {
    if (!window.confirm('Alle Antworten und Ergebnisse löschen?')) return;
    form.reset();
    clearGrading();
    records.forEach(record => { if (record.solution) record.solution.open = false; });
    updateProgress();
  });
  document.getElementById('print').addEventListener('click', () => window.print());
  updateProgress();
}());
