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

  const copy = value => JSON.parse(JSON.stringify(value));

  // In-memory attempt only. Snapshots are copied at every boundary so editing
  // answers or a returned export can never change previously graded evidence.
  function createAttempt(exam, attemptId, startedAt) {
    let submissions = [];
    const lockedNotes = Object.create(null);
    const questionSubmissions = [];
    const firstGraded = Object.create(null);

    function snapshot(draft, gradedAt = null, selected = exam.questions) {
      const items = selected.map(q => {
        const type = q.type ?? 'kprim';
        const entry = draft[q.id] || {};
        const answer = type === 'open' ? (entry.answer ?? '')
          : type === 'kprim' ? (entry.answer ?? [null, null, null, null])
            : (entry.answer ?? []);
        const blank = type === 'open' ? !answer.trim()
          : type === 'kprim' ? answer.every(a => a === null) : answer.length === 0;
        const complete = type === 'kprim' ? answer.every(a => a !== null) : !blank;
        const automatic = type !== 'open';
        return {
          question_id: q.id, type,
          task_families: q.task_families || [], topics: q.topics || [],
          source: q.source || '',
          answer: copy(answer), blank, complete,
          blank_judgments: type === 'kprim' ? answer.map((a, i) => a === null ? i : -1).filter(i => i >= 0) : [],
          grading_mode: automatic ? 'automatic' : 'manual_review',
          points_available: automatic ? (q.points ?? 1) : null,
          points_awarded: automatic && gradedAt !== null ? scoreQuestion(q, answer) : null,
          assessment_status: !automatic ? 'unassessed' : gradedAt === null ? 'not_graded' : 'graded',
          notes_before_grading: Object.hasOwn(lockedNotes, q.id) ? lockedNotes[q.id] : (entry.before || ''),
          first_graded_at: firstGraded[q.id] ?? null,
          phase: 'ungraded_draft',
          notes_after_grading: entry.after || ''
        };
      });
      return {
        graded_at: gradedAt,
        questions: items,
        automatic_points_awarded: gradedAt === null ? null
          : items.reduce((sum, q) => sum + (q.points_awarded ?? 0), 0),
        automatic_points_available: items.reduce((sum, q) => sum + (q.points_available ?? 0), 0),
        manual_review_count: items.filter(q => q.grading_mode === 'manual_review').length
      };
    }

    return {
      grade(draft, at, questionId = null) {
        const selected = questionId === null ? exam.questions
          : exam.questions.filter(q => q.id === questionId);
        if (!selected.length) throw new Error('Unknown question ID');
        const previous = new Set(Object.keys(firstGraded));
        selected.forEach(q => {
          if (!Object.hasOwn(lockedNotes, q.id)) {
            lockedNotes[q.id] = draft[q.id]?.before || '';
            firstGraded[q.id] = at;
          }
        });
        const history = questionId === null ? submissions : questionSubmissions;
        const submission = { submission_number: history.length + 1,
          scope: questionId === null ? 'exam' : 'question',
          phase: questionId === null
            ? (submissions.length ? 'correction_after_feedback' : 'first_graded_submission')
            : (previous.has(questionId) ? 'correction_after_feedback' : 'first_graded_submission'),
          ...snapshot(draft, at, selected) };
        submission.questions.forEach(q => {
          q.phase = previous.has(q.question_id) ? 'correction_after_feedback' : 'first_graded_submission';
        });
        history.push(submission);
        return copy(submission);
      },
      export(draft, at) {
        return copy({
          export_schema_version: 2, exported_at: at,
          exam: { id: exam.id, title: exam.title, content_version: exam.content_version },
          attempt: { id: attemptId, started_at: startedAt,
            notes_before_grading_locked: exam.questions.every(q => Object.hasOwn(lockedNotes, q.id)),
            locked_question_ids: Object.keys(lockedNotes),
            question_submissions: questionSubmissions,
            first_graded_submission: submissions[0] || null,
            subsequent_submissions: submissions.slice(1),
            current_draft: snapshot(draft) }
        });
      }
    };
  }

  // Plain text keeps the export portable across AI chat apps.
  function formatQuestionForAI(exam, question, entry) {
    const type = question.type ?? 'kprim';
    const judgment = value => value === true ? 'richtig (+)'
      : value === false ? 'falsch (−)' : 'unbeantwortet';
    const lines = [
      'Bitte erkläre mir diese Logikaufgabe Schritt für Schritt. Gehe besonders auf meine falschen oder fehlenden Antworten ein und gib nach Möglichkeit ein Gegenbeispiel.',
      'Falls ich alles richtig habe, erkläre die Begründung. Prüfe den Lösungsschlüssel kritisch und benenne mögliche Unklarheiten. Offene Antworten sind nicht automatisch bewertet.',
      'Halte nach jeder Aufgabe an und warte auf meine Fragen oder mein „Weiter“, bevor du mit der nächsten Aufgabe fortfährst.',
      '', `Prüfung: ${exam.title}`, `Aufgabe: ${question.id}`, question.prompt, ''
    ];
    if (type === 'open') {
      lines.push(`Meine Antwort: ${entry.answer || '(unbeantwortet)'}`,
        'Bewertung: Selbstkontrolle; nicht automatisch bewertet.');
    } else {
      question.options.forEach((option, index) => {
        const actual = type === 'kprim' ? judgment(entry.answer[index])
          : entry.answer.includes(index) ? 'ausgewählt' : 'nicht ausgewählt';
        const expected = type === 'kprim' ? judgment(question.correct[index])
          : question.correct.includes(index) ? 'auszuwählen' : 'nicht auszuwählen';
        const matches = type === 'kprim' ? entry.answer[index] === question.correct[index]
          : entry.answer.includes(index) === question.correct.includes(index);
        lines.push(`${index + 1}. ${option}`,
          `Meine Antwort: ${actual}; Lösungsschlüssel: ${expected}; ${matches ? 'korrekt' : 'abweichend'}.`);
      });
      lines.push(`Punkte: ${scoreQuestion(question, entry.answer)} / ${question.points ?? 1}`);
    }
    lines.push('', `Hinterlegte Erklärung / Musterlösung: ${question.solution || '(keine hinterlegt)'}`);
    if (question.source) lines.push(`Quellenhinweis (Quelltext nicht beigefügt): ${question.source}`);
    if (entry.before) lines.push('', `Mein Gedankengang vor der Auswertung: ${entry.before}`);
    if (entry.after) lines.push('', `Meine Reflexion nach der Auswertung: ${entry.after}`);
    return lines.join('\n');
  }

  // Pure grading and attempt state are testable without a browser dependency.
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { scoreQuestion, createAttempt, formatQuestionForAI };
    return;
  }

  const exam = JSON.parse(document.getElementById('exam-data').textContent);
  const form = document.getElementById('exam');
  const result = document.getElementById('result');
  const questions = document.getElementById('questions');
  const records = [];
  function newAttempt() {
    const started = new Date().toISOString();
    // crypto.randomUUID is not available in every file:// browser context.
    const bytes = crypto.getRandomValues(new Uint32Array(4));
    return createAttempt(exam, Array.from(bytes, n => n.toString(16).padStart(8, '0')).join(''), started);
  }
  let attempt = newAttempt();

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  document.title = exam.title;
  document.getElementById('title').textContent = exam.title;
  document.getElementById('description').textContent = exam.description || '';

  const promptCopyButton = document.getElementById('copy-export-prompt');
  const promptCopyStatus = document.getElementById('copy-export-prompt-status');
  const promptCopyFallback = document.getElementById('copy-export-prompt-fallback');
  promptCopyButton.addEventListener('click', async () => {
    const text = document.getElementById('export-help-prompt').textContent.replace(/\s+/g, ' ').trim();
    promptCopyFallback.value = text;
    promptCopyFallback.hidden = false;
    promptCopyStatus.textContent = 'Bitte den Prompt im Textfeld auswählen und kopieren.';
    try {
      await navigator.clipboard.writeText(text);
      promptCopyStatus.textContent = 'Prompt kopiert! In deinen KI-Chat einfügen.';
      promptCopyFallback.hidden = true;
    } catch {
      promptCopyFallback.focus();
      promptCopyFallback.select();
    }
  });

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
    const notes = {};
    for (const [phase, title] of [
      ['before', 'Vor der ersten Auswertung (optional): Gedankengang, Unsicherheit, Schwierigkeiten'],
      ['after', 'Nach der Auswertung (optional): Reflexion nach dem Feedback']
    ]) {
      const field = element('textarea');
      field.id = `notes-${phase}-${index}`;
      field.rows = 2;
      if (phase === 'after') field.disabled = true;
      const label = element('label', title);
      label.htmlFor = field.id;
      card.append(label, field);
      notes[phase] = field;
    }
    const gradeButton = element('button', 'Aufgabe auswerten');
    gradeButton.type = 'button';
    gradeButton.setAttribute('aria-label', `Aufgabe ${index + 1} auswerten`);
    card.append(gradeButton);
    feedback.setAttribute('role', 'status');
    const copyButton = element('button', 'Für KI kopieren');
    copyButton.type = 'button';
    copyButton.disabled = true;
    copyButton.hidden = true;
    copyButton.setAttribute('aria-label', `Aufgabe ${index + 1} für KI kopieren`);
    const copyStatus = element('p', '', 'muted');
    copyStatus.setAttribute('role', 'status');
    const copyFallback = element('textarea');
    copyFallback.readOnly = true;
    copyFallback.rows = 8;
    copyFallback.hidden = true;
    copyFallback.setAttribute('aria-label', `KI-Text für Aufgabe ${index + 1} zum manuellen Kopieren`);
    card.append(copyButton, copyStatus, copyFallback);
    const record = { q, card, inputs, labels, feedback, solution, textarea, notes,
      copyButton, copyStatus, copyFallback };
    copyButton.addEventListener('click', async () => {
      if (copyButton.disabled) return;
      const text = formatQuestionForAI(exam, q, draft()[q.id]);
      // Offer manual copying immediately, including in file:// contexts.
      copyFallback.value = text;
      copyFallback.hidden = false;
      copyStatus.textContent = 'Text auswählen und kopieren, dann in einen KI-Chat einfügen. Enthält deine Antwort und Notizen; es wird nichts automatisch an eine KI gesendet.';
      try {
        await navigator.clipboard.writeText(text);
        if (copyFallback.value === text && !copyButton.disabled) {
          copyStatus.textContent = 'Kopiert! In einen KI-Chat einfügen. Enthält deine Antwort und Notizen; es wurde nichts automatisch an eine KI gesendet.';
        }
      } catch {
        if (copyFallback.value === text && !copyButton.disabled) {
          copyFallback.focus();
          copyFallback.select();
        }
      }
    });
    gradeButton.addEventListener('click', () => {
      attempt.grade(draft(), new Date().toISOString(), q.id);
      showGrading(record);
      updateAttemptStatus();
    });
    questions.append(card);
    records.push(record);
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

  function draft() {
    return Object.fromEntries(records.map(record => [record.q.id, {
      answer: record.q.type === 'open' ? record.textarea.value : answers(record),
      before: record.notes.before.value, after: record.notes.after.value
    }]));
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

  function clearGrading(selected = records) {
    result.hidden = true;
    selected.forEach(record => {
      record.card.classList.remove('correct', 'partial', 'incorrect');
      record.feedback.hidden = true;
      record.copyButton.disabled = true;
      record.copyButton.hidden = true;
      record.copyStatus.textContent = '';
      record.copyFallback.hidden = true;
      record.copyFallback.value = '';
      record.labels.forEach(label => label.classList.remove('answer-key'));
      if (record.solution && record.q.type !== 'open') {
        record.solution.hidden = true;
        record.solution.open = false;
      }
    });
  }

  function clearCopyPreview(record) {
    record.copyStatus.textContent = '';
    record.copyFallback.hidden = true;
    record.copyFallback.value = '';
  }

  form.addEventListener('input', event => {
    const changed = records.find(record => Object.values(record.notes).includes(event.target));
    if (changed) clearCopyPreview(changed);
    // Notes are context, never answers or a reason to invalidate points.
    if (!records.some(record => Object.values(record.notes).includes(event.target))) {
      const record = records.find(record => record.textarea === event.target || record.inputs.includes(event.target));
      if (record) clearGrading([record]);
      updateProgress();
    }
  });

  function updateAttemptStatus() {
    const count = records.filter(record => record.notes.before.readOnly).length;
    document.getElementById('attempt-status').textContent =
      `${count} / ${records.length} Aufgaben erstmals ausgewertet. Vorabnotizen dieser Aufgaben sind gesperrt; erneute Auswertungen gelten als Korrekturen nach Feedback.`;
  }

  function showGrading(record) {
    clearCopyPreview(record);
    record.copyButton.disabled = false;
    record.copyButton.hidden = false;
    record.notes.before.readOnly = true;
    record.notes.after.disabled = false;
    const { q, card, labels, feedback, solution } = record;
    if (q.type === 'open') {
      feedback.textContent = 'Offene Aufgabe zur Selbstkontrolle; keine automatische Bewertung.';
      feedback.hidden = false;
      return;
    }
    const selected = answers(record);
    const points = scoreQuestion(q, selected);
    const max = q.points ?? 1;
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
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    const submission = attempt.grade(draft(), new Date().toISOString());
    records.forEach(showGrading);
    updateAttemptStatus();
    const earned = submission.automatic_points_awarded;
    const possible = submission.automatic_points_available;
    const unanswered = records.filter(record => record.q.type !== 'open' && !isComplete(record)).length;
    const openCount = records.filter(record => record.q.type === 'open').length;
    result.textContent = possible
      ? `${earned} / ${possible} Punkte (${Math.round(100 * earned / possible)} %). `
        + `${unanswered} Auswahlaufgaben nicht vollständig beantwortet. `
      : 'Keine automatisch bewertbaren Aufgaben. ';
    result.textContent += `${openCount} offene Aufgaben zur Selbstkontrolle; nicht in der Punktzahl enthalten.`;
    result.hidden = false;
    result.focus();
  });

  document.getElementById('restart').addEventListener('click', () => {
    if (!window.confirm('Alle Antworten, Notizen, Erstabgabe und Korrekturen dieses Versuchs löschen? Bereits heruntergeladene Dateien bleiben erhalten.')) return;
    form.reset();
    attempt = newAttempt();
    records.forEach(record => {
      record.notes.before.readOnly = false;
      record.notes.after.disabled = true;
    });
    document.getElementById('attempt-status').textContent = 'Noch keine Auswertung. Vorabnotizen sind bis zur ersten Auswertung bearbeitbar.';
    clearGrading();
    records.forEach(record => { if (record.solution) record.solution.open = false; });
    updateProgress();
  });
  document.getElementById('download-results').addEventListener('click', () => {
    const data = attempt.export(draft(), new Date().toISOString());
    const blob = new Blob([JSON.stringify(data, null, 2) + '\n'], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = element('a');
    link.href = url;
    link.download = `logik-ergebnisse-${data.attempt.id}.json`;
    document.body.append(link);
    link.click();
    link.remove();
    // Allow the browser to start reading the Blob before releasing it.
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  document.getElementById('print').addEventListener('click', () => window.print());
  updateProgress();
}());
