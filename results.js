const queryInput = document.querySelector('#result-query');
const resultCount = document.querySelector('#result-count');
const emptyMessage = document.querySelector('#no-results');

function normalizeSearchText(text) {
  return text.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
}

const results = Array.from(document.querySelectorAll('#results-list > li'), (item) => ({
  item,
  text: normalizeSearchText(item.textContent),
}));

function filterResults() {
  const terms = normalizeSearchText(queryInput.value).trim().split(/\s+/).filter(Boolean);
  let visibleCount = 0;

  for (const { item, text } of results) {
    const matches = terms.every((term) => text.includes(term));
    item.hidden = !matches;
    visibleCount += Number(matches);
  }

  const label = visibleCount === 1 ? 'result' : 'results';
  resultCount.textContent = terms.length
    ? `${visibleCount} ${label} found`
    : `${results.length} public results`;
  emptyMessage.hidden = visibleCount > 0;
}

queryInput.addEventListener('input', filterResults);
filterResults();
document.querySelector('#result-search').hidden = false;
