(() => {
  const figure = document.querySelector('.paper-figure');
  if (!figure) return;
  const tabs = figure.querySelector('.figure-tabs');
  const buttons = Array.from(tabs.querySelectorAll('button'));
  const views = Array.from(figure.querySelectorAll('.figure-state'));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let current = 0;
  let motion = 0;

  // Interpolate only matching geometry in drawings whose two states share coordinates.
  function animateChange(before, after) {
    if (reduced.matches || document.hidden) return;
    const drawing = after.querySelector('svg');
    const morphs = [];
    if (figure.dataset.morph === 'true') {
      const old = before.querySelector('svg').children;
      const next = drawing.children;
      if (old.length === next.length) {
        for (let i = 0; i < next.length; i++) {
          if (old[i].tagName !== next[i].tagName || old[i].className.baseVal !== next[i].className.baseVal) continue;
          for (const key of ['cx','cy','r','x','y','x1','x2','y1','y2','points']) {
            if (!next[i].hasAttribute(key) || !old[i].hasAttribute(key)) continue;
            const end = next[i].getAttribute(key);
            const start = old[i].getAttribute(key);
            if (start === end) continue;
            const from = start.trim().split(/[ ,]+/).map(Number);
            const to = end.trim().split(/[ ,]+/).map(Number);
            if (from.length === to.length && from.every(Number.isFinite) && to.every(Number.isFinite)) {
              morphs.push({element:next[i], key, from, to, end});
            }
          }
        }
      }
    }
    if (!morphs.length) {
      const strokes = drawing.querySelectorAll('line.accent,polyline.accent,polygon.accent');
      for (const el of strokes) {
        const length = el.getTotalLength();
        if (length) el.animate([{strokeDasharray:length,strokeDashoffset:length}, {strokeDasharray:length,strokeDashoffset:0}], {duration:310,easing:'ease-out'});
      }
      drawing.animate([{opacity:.65},{opacity:1}], {duration:190});
      return;
    }
    const start = performance.now();
    const finish = () => morphs.forEach(m => m.element.setAttribute(m.key,m.end));
    settle = finish;
    function frame(now) {
      const fraction = Math.min(1,Math.max(0,(now-start)/310));
      const t = 1 - (1-fraction)**3;
      for (const m of morphs) {
        const value = m.from.map((v,i) => v+(m.to[i]-v)*t);
        m.element.setAttribute(m.key,value.join(' '));
      }
      if (fraction < 1 && !reduced.matches) motion=requestAnimationFrame(frame);
      else {finish(); settle=null; motion=0;}
    }
    frame(start);
  }
  let settle = null;
  function stopMotion() {
    cancelAnimationFrame(motion);
    if (settle) settle();
    settle = null;
    for (const anim of figure.getAnimations({subtree:true})) anim.cancel();
  }
  function select(index, animate=true) {
    stopMotion();
    const previous = views[current];
    current = index;
    for (let i=0;i<buttons.length;i++) {
      const active = i === index;
      buttons[i].setAttribute('aria-selected',String(active));
      buttons[i].tabIndex = active ? 0 : -1;
      views[i].setAttribute('aria-hidden',String(!active));
      views[i].inert = !active;
      if (!active) {
        const details=views[i].querySelector('.figure-values');
        if (details) details.open=false;
        const tip=views[i].querySelector('.plot-readout');
        if (tip) tip.hidden=true;
      }
    }
    if (animate && previous !== views[index]) animateChange(previous,views[index]);
  }
  tabs.setAttribute('role','tablist');
  buttons.forEach((b,i) => {
    b.setAttribute('role','tab');
    views[i].setAttribute('role','tabpanel');
    views[i].setAttribute('aria-labelledby',b.id);
    views[i].tabIndex=0;
    b.addEventListener('click',() => select(i));
    b.addEventListener('keydown',event => {
      const count=buttons.length;
      const next={ArrowRight:(i+1)%count,ArrowLeft:(i+count-1)%count,Home:0,End:count-1}[event.key];
      if (next === undefined) return;
      event.preventDefault(); select(next); buttons[next].focus();
    });
  });
  figure.classList.add('enhanced');
  select(0,false);
  tabs.hidden=false;
  reduced.addEventListener('change',stopMotion);
  document.addEventListener('visibilitychange',() => {if (document.hidden) stopMotion();});

  for(const surface of figure.querySelectorAll('.figure-surface')) {
    if (!surface.querySelector('.plot-bin')) continue;
    const tip=document.createElement('span');
    tip.className='plot-readout';tip.hidden=true;tip.setAttribute('aria-hidden','true');
    surface.append(tip);
    function inspect(event) {
      const bin=event.target.closest('.plot-bin');
      if (!bin) {tip.hidden=true;return;}
      tip.textContent=bin.dataset.x+' · '+bin.dataset.y;
      const area=surface.getBoundingClientRect(),target=bin.getBoundingClientRect();
      tip.hidden=false;
      const half=tip.offsetWidth/2+5;
      tip.style.left=Math.max(half,Math.min(area.width-half,target.left-area.left+target.width/2))+'px';
    }
    surface.querySelectorAll('.plot-bin title').forEach(el=>el.remove());
    surface.addEventListener('pointermove',inspect);
    surface.addEventListener('click',inspect);
    surface.addEventListener('pointerleave',()=>{tip.hidden=true;});
  }

  const expand = figure.querySelector('.expand-figure');
  if (typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;
  const dialog=document.createElement('dialog');
  dialog.className='figure-dialog';
  dialog.setAttribute('aria-labelledby','figure-title');
  const origin=document.createElement('div');
  document.body.append(dialog);
  function restore() {
    if (!origin.isConnected) return;
    origin.replaceWith(figure);
    document.documentElement.classList.remove('figure-open');
    expand.innerHTML='Enlarge<span aria-hidden="true"> ⤢</span>';
    expand.setAttribute('aria-label','Enlarge figure');
    expand.focus({preventScroll:true});
  }
  expand.setAttribute('aria-label','Enlarge figure');
  expand.setAttribute('aria-haspopup','dialog');
  expand.addEventListener('click',() => {
    if (dialog.open) {dialog.close();return;}
    origin.style.height=figure.getBoundingClientRect().height+'px';
    figure.replaceWith(origin);
    dialog.append(figure);
    expand.textContent='Close';
    expand.setAttribute('aria-label','Close enlarged figure');
    dialog.showModal();
    document.documentElement.classList.add('figure-open');
    expand.focus({preventScroll:true});
  });
  dialog.addEventListener('close',restore);
  dialog.addEventListener('click',event => {if (event.target === dialog) dialog.close();});
  expand.hidden=false;
})();
