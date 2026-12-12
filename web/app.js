/* No modules, fetches, storage, or external resources: works via file:// too. */
(function () {
  'use strict';

  function scoreQuestion(question, selected) {
    const expected = question.correct;
    if ((question.type ?? 'kprim') === 'kprim') {
      const correct = expected.filter((answer, index) => selected[index] === answer).length;
      return (question.points ?? 1) * (correct === 4 ? 1 : correct === 3 ? 0.5 : 0);
    }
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

  exam.questions.forEach((question, index) => {
    const q = { ...question, type: question.type ?? 'kprim' };
    const card = element('fieldset', undefined, 'question');
    card.append(element('legend', `Aufgabe ${index + 1}`));
    const kind = q.type === 'open' ? 'Offene Aufgabe · Selbstkontrolle'
      : `${q.type === 'kprim' ? 'Kprim · Jede Aussage als richtig oder falsch beurteilen'
        : q.type === 'single' ? 'Einzelauswahl' : 'Mehrfachauswahl'} · ${q.points ?? 1} Punkte`;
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
    } else if (q.type === 'kprim') {
      q.options.forEach((option, optionIndex) => {
        const statement = element('fieldset', undefined, 'statement');
        statement.append(element('legend', `${optionIndex + 1}. ${option}`));
        [true, false].forEach(answer => {
          const label = element('label', undefined, 'option');
          const input = element('input');
          input.type = 'radio';
          input.name = `question-${index}-statement-${optionIndex}`;
          input.value = String(answer);
          label.append(input, element('span', answer ? 'Richtig (+)' : 'Falsch (−)'));
          statement.append(label);
          inputs.push(input);
          labels.push(label);
        });
        card.append(statement);
      });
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

  function answers(record) {
    if (record.q.type !== 'kprim') {
      return record.inputs.flatMap((input, index) => input.checked ? [index] : []);
    }
    return record.q.options.map((_, index) => {
      const yes = record.inputs[index * 2];
      const no = record.inputs[index * 2 + 1];
      return yes.checked ? true : no.checked ? false : null;
    });
  }

  function isComplete(record) {
    const selected = answers(record);
    return record.q.type === 'kprim' ? selected.every(answer => answer !== null) : selected.length > 0;
  }

  function updateProgress() {
    const mc = records.filter(record => record.q.type !== 'open');
    const answered = mc.filter(isComplete).length;
    document.getElementById('progress').textContent = `${answered} / ${mc.length} Auswahlaufgaben vollständig beantwortet`;
  }

  function clearGrading() {
    graded = false;
    result.hidden = true;
    records.forEach(record => {
      record.card.classList.remove('correct', 'partial', 'incorrect');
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
      const selected = answers(record);
      const points = scoreQuestion(q, selected);
      const max = q.points ?? 1;
      earned += points;
      possible += max;
      if (!isComplete(record)) unanswered++;
      card.classList.toggle('correct', points === max);
      card.classList.toggle('partial', points > 0 && points < max);
      card.classList.toggle('incorrect', points === 0);
      const verdict = points === max ? 'Richtig' : points > 0 ? 'Teilweise richtig' : 'Nicht richtig';
      const key = q.type === 'kprim'
        ? q.correct.map((answer, index) => `${index + 1}: ${answer ? 'richtig' : 'falsch'}`).join('; ')
        : q.correct.map(index => q.options[index]).join('; ');
      feedback.textContent = `${verdict}${isComplete(record) ? '' : ' (unvollständig beantwortet)'}: `
        + `${points} / ${max} Punkte. Lösung: ${key}`;
      feedback.hidden = false;
      labels.forEach((label, index) => {
        const correct = q.type === 'kprim'
          ? q.correct[Math.floor(index / 2)] === (index % 2 === 0)
          : q.correct.includes(index);
        label.classList.toggle('answer-key', correct);
      });
      if (solution) solution.hidden = false;
    });
    const openCount = records.filter(record => record.q.type === 'open').length;
    result.textContent = possible
      ? `${earned} / ${possible} Punkte (${Math.round(100 * earned / possible)} %). `
        + `${unanswered} Auswahlaufgaben nicht vollständig beantwortet. `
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
