(() => {
  const data = document.querySelector('.experiment-data');
  if (!data) return;
  const model = JSON.parse(data.textContent);
  const panel = data.closest('.figure-state');
  const controls = panel.querySelector('.figure-experiment');
  const svg = panel.querySelector('svg');
  const ns = 'http://www.w3.org/2000/svg';
  const layer = document.createElementNS(ns,'g');
  svg.append(layer);
  const out = document.createElement('output');
  out.className='experiment-reading';

  function draw(tag, attributes) {
    const el=document.createElementNS(ns,tag);
    for (const [key,value] of Object.entries(attributes)) el.setAttribute(key,value);
    layer.append(el);
    return el;
  }
  function field(name, input) {
    const label=document.createElement('label');
    const title=document.createElement('span');
    title.textContent=name;
    label.append(title,input);
    controls.append(label);
  }
  function slider(name,min,max,initial,update) {
    const input=document.createElement('input');
    input.type='range'; input.min=min; input.max=max; input.value=initial;
    field(name,input);
    input.addEventListener('input',()=>update(Number(input.value)));
    update(initial);
  }
  if (model.type==='six-design') {
    const select = document.createElement('select');
    for (const points of model.subsets) select.add(new Option(points.join(', '),points.join(',')));
    field('Six points in the design',select);
    function markBlocks() {
      const chosen = new Set(select.value.split(',').map(Number));
      const omissions = [];
      for (const row of svg.querySelectorAll('[data-omits]')) {
        const omitted = Number(row.dataset.omits);
        const contains = !chosen.has(omitted);
        if (contains) omissions.push(omitted);
        for (const point of row.querySelectorAll('circle')) point.setAttribute('class',contains?'hot':'point');
      }
      out.value = 'Containing blocks: omit ' + omissions.join(' or omit ') + '.';
    }
    select.addEventListener('change',markBlocks);
    markBlocks();
  }
  if (model.type==='area') {
    const hull=svg.querySelector('polygon.area');
    svg.querySelectorAll('circle').forEach(el=>el.remove());
    slider('Area of the unit square (%)',1,99,25,value => {
      const {vertices,perimeter}=model.samples[value-1];
      hull.setAttribute('points',vertices.map(p=>p.join(',')).join(' '));
      layer.replaceChildren();
      for (const [cx,cy] of vertices) {
        const corner=[143,337].includes(cx)&&[43,237].includes(cy);
        draw('circle',{cx,cy,r:corner?4:7,class:corner?'point':'hot'});
      }
      out.value='Area '+(value/100).toFixed(2)+' · Maximum perimeter '+perimeter.toFixed(4);
    });
  }
  if (model.type==='latitude') {
    const front=svg.querySelector('.latitude-front');
    const back=svg.querySelector('.latitude-back');
    const mark=svg.querySelector('.latitude-dot');
    slider('Height on the reference sphere (%)',-100,100,50,value => {
      const h=value/100, r=Math.sqrt(Math.max(0,1-h*h));
      const at=t=>[240+99*r*Math.cos(t),140-99*(.90*h+.43589*r*Math.sin(t))];
      for (const [el,visible] of [[front,true],[back,false]]) {
        const parts=[];let pen=false;
        for(let i=0;i<=120;i++) {
          const t=i*Math.PI/60;
          if ((.43589*h-.90*r*Math.sin(t)>=0)!==visible) {pen=false;continue;}
          parts.push((pen?'L':'M')+at(t).join(',')); pen=true;
        }
        el.setAttribute('d',parts.join(' '));
      }
      const [x,y]=at(-Math.PI/2);
      mark.setAttribute('cx',x); mark.setAttribute('cy',y);
      const P=(231*h**6-315*h**4+105*h*h-5)/16;
      out.value='u₃ = '+h.toFixed(2)+' · P₆(u₃) = '+P.toFixed(5);
    });
  }
  if (model.type==='flip') {
    const select=document.createElement('select');
    model.flips.forEach(([a,b],i)=>select.add(new Option(a[0]+'–'+a[1]+' ↔ '+b[0]+'–'+b[1],i)));
    field('Diagonal exchange',select);
    const toggle=document.createElement('button');
    toggle.type='button';toggle.className='swap-diagonal';
    controls.append(toggle);
    let after=false;
    const edges=Array.from(svg.querySelectorAll('line'));
    const nodes=Array.from(svg.querySelectorAll(':scope > circle'));
    function update() {
      const [from,to,signs]=model.flips[Number(select.value)];
      const pair=(after?to:from).split('').map(Number);
      const base=model.base.filter(([a,b])=>String(a)+b!==from);
      for(const [i,[a,b]] of [...base,pair].entries()){
        const el=edges[i],p=model.vertices[a],q=model.vertices[b];
        for(const [k,v] of Object.entries({x1:p[0],y1:p[1],x2:q[0],y2:q[1]}))el.setAttribute(k,v);
        el.setAttribute('class',i===base.length?'accent':'edge');
      }
      nodes.forEach((el,i)=>el.setAttribute('class',pair.includes(i)?'hot':'point'));
      toggle.textContent=after?'Restore original edge':'Exchange diagonal';
      out.value='Edge '+pair.join('–')+' · Row signs '+signs[0]+', '+signs[1];
    }
    select.addEventListener('change',()=>{after=false;update();});
    toggle.addEventListener('click',()=>{after=!after;update();});
    update();
  }
  if (model.type==='injection') {
    const chosen=[0,1,2], selects=[];
    const cells=Array.from(svg.querySelectorAll('rect'));
    const digits=Array.from(svg.querySelectorAll('text'));
    function update() {
      for(let i=0;i<15;i++) {
        const selected=chosen[Math.floor(i/5)]===i%5;
        cells[i].setAttribute('class',selected?'solid':'tile');
        digits[i].setAttribute('class',selected?'node-text':'cell-text');
      }
      const v=chosen.map((c,r)=>model.rows[r][c]).sort((a,b)=>a-b);
      const totals=[v[0],v[0]+v[1],v[0]+v[1]+v[2]];
      const fail=totals.findIndex((n,i)=>n<[1,3,7][i]);
      out.value='Prefix sums '+totals.join(', ')+' · '+['First','Second','Third'][fail]+' condition fails';
    }
    function choose(row,col) {
      const other=chosen.indexOf(col);
      if(other!==-1&&other!==row) chosen[other]=chosen[row];
      chosen[row]=col;
      selects.forEach((s,j)=>s.value=chosen[j]);update();
    }
    const group=document.createElement('div');
    group.className='column-selectors';controls.append(group);
    for(let row=0;row<3;row++) {
      const label=document.createElement('label'), select=document.createElement('select');
      for(let c=0;c<5;c++) select.add(new Option('Col '+(c+1),c));
      select.value=row;selects.push(select);
      label.append('Row '+(row+1),select);group.append(label);
      select.addEventListener('change',()=>choose(row,Number(select.value)));
    }
    cells.forEach((el,i)=>{
      for (const target of [el,digits[i]]) {
        target.style.cursor='pointer';
        target.addEventListener('click',()=>choose(Math.floor(i/5),i%5));
      }
    });
    update();
  }
  if (model.type==='route' || model.type==='pair') {
    const route=model.type==='route';
    const labels=route ? model.vertices.map((_,i)=>String(i+1)) : model.points.map(([x,y])=>'('+x+', '+y+')');
    const positions=route ? model.vertices : model.points.map(([x,y])=>[135+52*x,238-47*y]);
    const selected=route ? [1,4] : [1,5];
    const selectors=[];
    const ring=(x,y)=>draw('circle',{cx:x,cy:y,r:route?16:10,class:'marker'});
    const optionGroups=document.createElement('div');
    optionGroups.className='pair-selectors';
    controls.append(optionGroups);
    for (const [i,name] of (route?['From vertex','To vertex']:['First point','Second point']).entries()) {
      const label=document.createElement('label');
      const select=document.createElement('select');
      labels.forEach((v,j)=>select.add(new Option(v,j)));
      select.value=selected[i]; selectors.push(select);
      label.append(name,select);optionGroups.append(label);
      select.addEventListener('change',()=>pick(i,Number(select.value)));
    }
    function update() {
      const [a,b]=selected;
      layer.replaceChildren();
      if (route) {
        const first=a+1,last=b+1;
        const key=[first,last].sort((x,y)=>x-y).join('');
        const [weight,seq]=model.routes[key];
        const path=first<last ? [...seq] : [...seq].reverse();
        const used=new Set(path.slice(1).map((p,i)=>[path[i],p].sort().join('')));
        svg.querySelectorAll('line').forEach(el=>{
          const index=(x,y)=>positions.findIndex(p=>p[0]===Number(el.getAttribute(x))&&p[1]===Number(el.getAttribute(y)))+1;
          const key=[index('x1','y1'),index('x2','y2')].sort().join('');
          el.setAttribute('class',used.has(key)?'accent':'edge');
        });
        svg.querySelectorAll(':scope > circle').forEach((el,i)=>el.setAttribute('class',path.includes(String(i+1))?'hot':'point'));
        out.value=path.join(' → ')+' · Weight '+weight;
      } else {
        const [x,y]=model.points[a].map((v,i)=>(v+model.points[b][i])%5);
        const cx=135+52*x,cy=238-47*y;
        draw('line',{x1:cx-7,y1:cy-7,x2:cx+7,y2:cy+7,class:'sum-mark'});
        draw('line',{x1:cx-7,y1:cy+7,x2:cx+7,y2:cy-7,class:'sum-mark'});
        out.value=labels[a]+' + '+labels[b]+' = ('+x+', '+y+') mod 5';
      }
      ring(...positions[a]);ring(...positions[b]);
    }
    function pick(which,index) {
      if (index===selected[1-which]) selected[1-which]=selected[which];
      selected[which]=index;
      selectors.forEach((select,i)=>{select.value=selected[i];});
      update();
    }
    let next=0;
    svg.addEventListener('click',event=>{
      const matrix=svg.getScreenCTM();
      if (!matrix) return;
      const p=new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse());
      const index=positions.findIndex(([x,y])=>Math.hypot(p.x-x,p.y-y)<=18);
      if (index>=0) {pick(next,index);next=1-next;}
    });
    svg.classList.add('pickable');
    update();
  }
  controls.append(out);
  controls.hidden=false;
})();
