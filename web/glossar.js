(() => {
  'use strict';
  const controls = document.getElementById('glossary-controls');
  const search = document.getElementById('glossary-search');
  const topic = document.getElementById('glossary-topic');
  const status = document.getElementById('glossary-status');
  const empty = document.getElementById('glossary-empty');
  // Fold both umlauts and their ASCII spellings, and allow unaccented searches.
  function normalize(text) {
    return text.toLocaleLowerCase('de').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
      .replace(/ae/g, 'a').replace(/oe/g, 'o').replace(/ue/g, 'u').replace(/ß/g, 'ss');
  }
  const sections = [...document.querySelectorAll('.glossary-section')].map((element, index) => ({
    element,
    key: element.id.slice('topic-'.length),
    count: element.querySelector('.topic-count'),
    option: topic.options[index + 1],
    title: topic.options[index + 1].textContent.replace(/ \(\d+\)$/, ''),
    rows: [...element.querySelectorAll('.glossary-row')].map(row => ({
      element: row,
      text: normalize([...row.cells].map(cell => cell.textContent).join(' '))
    }))
  }));
  const total = sections.reduce((sum, section) => sum + section.rows.length, 0);

  function filter() {
    const words = normalize(search.value).trim().split(/\s+/).filter(Boolean);
    let visible = 0;
    let visibleTopics = 0;
    let matches = 0;
    for (const section of sections) {
      let count = 0;
      const selected = !topic.value || topic.value === section.key;
      for (const row of section.rows) {
        const found = words.every(word => row.text.includes(word));
        if (found) count += 1;
        row.element.hidden = !found || !selected;
      }
      matches += count;
      section.count.textContent = `(${count} / ${section.rows.length})`;
      section.option.textContent = `${section.title} (${count})`;
      section.element.hidden = !selected || count === 0;
      if (!section.element.hidden) {
        visible += count;
        visibleTopics += 1;
      }
    }
    topic.options[0].textContent = `Alle Themen (${matches})`;
    status.textContent = `${visible} von ${total} Begriffen · ${visibleTopics} von ${sections.length} Themen`;
    empty.hidden = visible !== 0;
  }

  controls.addEventListener('submit', event => event.preventDefault());
  search.addEventListener('input', filter);
  search.addEventListener('search', filter);
  topic.addEventListener('change', filter);
  controls.addEventListener('reset', event => {
    event.preventDefault();
    search.value = '';
    topic.value = '';
    filter();
    search.focus();
  });
  document.getElementById('glossary-print').addEventListener('click', () => window.print());
  controls.hidden = false;
  filter();
})();
