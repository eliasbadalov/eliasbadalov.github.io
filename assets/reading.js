(() => {
  const diagram = document.querySelector('.fano-plate');
  if (diagram) {
    const triples = [...diagram.querySelectorAll('[data-triple]')];
    const dots = [...diagram.querySelectorAll('[data-point]')];
    const readout = diagram.querySelector('#triple-readout');
    const glyph = diagram.querySelector('svg');
    glyph.setAttribute('role', 'group');
    let index = 0;
    let first = null;

    function highlight(next) {
      first = null;
      index = next;
      const labels = triples[next].dataset.triple.split(' ');
      triples.forEach((line, i) => line.classList.toggle('is-lit', i === next));
      for (const dot of dots) {
        dot.classList.toggle('is-lit', labels.includes(dot.dataset.point));
        dot.classList.remove('picked');
        dot.parentNode.setAttribute('aria-pressed', 'false');
      }
      readout.value = labels.join(' · ');
    }
    function choose(dot) {
      const n = dot.dataset.point;
      if (first === n) return highlight(index);
      if (first !== null) {
        const next = triples.findIndex(line => {
          const ids = line.dataset.triple.split(' ');
          return ids.includes(first) && ids.includes(n);
        });
        return highlight(next);
      }
      first = n;
      for (const line of triples) line.classList.remove('is-lit');
      for (const pt of dots) pt.classList.remove('is-lit');
      dot.classList.add('picked');
      dot.parentNode.setAttribute('aria-pressed','true');
      readout.value = 'Point ' + n + ' selected';
    }
    for (const [i, dot] of dots.entries()) {
      const ns = 'http://www.w3.org/2000/svg';
      const group = document.createElementNS(ns, 'g');
      group.classList.add('point-control');
      group.setAttribute('tabindex', i === 0 ? '0' : '-1');
      group.setAttribute('role', 'button');
      group.setAttribute('aria-label', 'Point ' + dot.dataset.point);
      group.setAttribute('aria-pressed','false');
      const hit = document.createElementNS(ns,'circle');
      for (const key of ['cx','cy']) hit.setAttribute(key, dot.getAttribute(key));
      hit.setAttribute('r','15');
      hit.classList.add('point-hit');
      dot.replaceWith(group);
      group.append(hit,dot);
      group.addEventListener('click', () => choose(dot));
      group.addEventListener('keydown', event => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          choose(dot);
        } else if (event.key.startsWith('Arrow')) {
          event.preventDefault();
          const step = ['ArrowLeft','ArrowUp'].includes(event.key) ? -1 : 1;
          const target = dots[(i + step + dots.length) % dots.length].parentNode;
          group.setAttribute('tabindex','-1');
          target.setAttribute('tabindex','0');
          target.focus();
        } else if (event.key === 'Escape') highlight(index);
      });
    }
    diagram.querySelector('.fano-control').hidden = false;
    diagram.querySelector('#next-triple').addEventListener('click', () => highlight((index+1)%triples.length));
    diagram.querySelector('.fano-hint').hidden=false;
  }

  const back = document.querySelector('.back-link');
  if (back) {
    const restore = new URLSearchParams(location.search);
    const filters = new URLSearchParams();
    for (const key of ['q','kind','subject']) if (restore.get(key)) filters.set(key,restore.get(key));
    if (filters.size) {
      back.href = 'results.html?' + filters;
      back.textContent = 'Back to filtered papers';
    }
  }
  const form = document.querySelector('#result-search');
  if (!form) return;
  const list = document.querySelector('#results-list');
  const query = form.elements.q, subject = form.elements.subject, kind = form.elements.kind;
  const normalize = value => value.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
  const solved = new Set([...document.querySelectorAll('.statement-index h3 a')].map(a=>a.getAttribute('href')));
  const rows = [...list.children].map(el => {
    const href = el.querySelector('h2 a')?.getAttribute('href');
    return {el, subject:el.dataset.subject || el.querySelector('.result-field')?.textContent.trim() || '',
      kind:el.dataset.kind || (solved.has(href) ? 'Conjecture settlement' : 'Other contribution'),
      text:normalize((el.dataset.search || '') + ' ' + el.textContent)};
  });
  // Older publishing tools may append a public entry before the next catalogue rebuild.
  for (const label of new Set(rows.map(row=>row.subject))) {
    if (label && ![...subject.options].some(o=>o.value===label)) subject.add(new Option(label,label));
  }
  const number = document.querySelector('#result-count');
  const empty = document.querySelector('#no-results');
  const view = document.querySelector('#show-summaries');
  const controls = [query, subject, kind];
  function restore() {
    const params = new URLSearchParams(location.search);
    for (const control of controls) {
      const value = params.get(control.name) || '';
      control.value = control === query || [...control.options].some(o => o.value === value) ? value : '';
    }
  }
  function params() {
    const search = new URLSearchParams();
    for (const control of controls) if (control.value.trim()) search.set(control.name,control.value.trim());
    return search;
  }
  function filter(updateURL) {
    const words = normalize(query.value.trim()).split(/\s+/).filter(Boolean);
    let total = 0;
    for (const row of rows) {
      const match = (!subject.value || row.subject===subject.value) && (!kind.value || row.kind===kind.value)
        && words.every(word=>row.text.includes(word));
      if (row.el.hidden === match) row.el.hidden=!match;
      if (match) total++;
    }
    number.textContent = total + (total===1 ? ' public paper' : ' public papers');
    empty.hidden = total!==0;
    if (updateURL) {
      const search=params().toString();
      try { history.replaceState(null,'',location.pathname+(search?'?'+search:'')); } catch {}
    }
  }
  function carry(event) {
    const a=event.target.closest('article h2 a, article a[href$="#figure"]');
    if (!a) return;
    const dest=new URL(a.href);
    dest.search=params().toString();
    a.href=dest.href;
  }
  for (const type of ['click','auxclick','contextmenu']) list.addEventListener(type,carry);
  form.addEventListener('input',()=>filter(true));
  form.addEventListener('submit',event=>event.preventDefault());
  form.addEventListener('reset',()=>setTimeout(()=>{filter(true);query.focus();},0));
  try {view.checked=localStorage.getItem('journal-show-summaries')!=='false';} catch {}
  const density = () => list.classList.toggle('compact',!view.checked);
  density();
  view.addEventListener('change',()=>{
    density();
    try {localStorage.setItem('journal-show-summaries',String(view.checked));} catch {}
  });
  function openFragment() {
    if (location.hash==='#solved-conjectures') document.querySelector('.statement-index details').open=true;
  }
  window.addEventListener('hashchange',openFragment);
  window.addEventListener('popstate',()=>{restore();filter(false);openFragment();});
  restore();filter(false);openFragment();
  form.hidden=false;view.closest('label').hidden=false;
})();
