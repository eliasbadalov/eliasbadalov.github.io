(() => {
  const form=document.querySelector('#find-figure');
  if (!form) return;
  const input=form.querySelector('input');
  const nav=document.querySelector('#subjects');
  const count=document.querySelector('#figure-count');
  const clear=form.querySelector('button');
  const fold=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLocaleLowerCase();
  const sections=Array.from(document.querySelectorAll('.gallery-group'), el=>{
    const h=el.querySelector('h2');
    const items=Array.from(el.querySelectorAll('.figure-preview'),link=>({
      link, text:fold(link.textContent+' '+h.textContent)
    }));
    return {el,items,anchor:nav.querySelector('a[href="#'+h.id+'"]')};
  });
  const total=sections.reduce((n,s)=>n+s.items.length,0);
  function filter(updateURL) {
    const value=input.value.trim();
    const words=fold(value).split(/\s+/).filter(Boolean);
    let matched=0;
    for (const group of sections) {
      let visible=false;
      for (const item of group.items) {
        const show=words.every(w=>item.text.includes(w));
        item.link.hidden=!show;
        if(show){matched++;visible=true;}
      }
      group.el.hidden=!visible;
      group.anchor.hidden=!visible;
    }
    nav.hidden=matched===0;
    document.querySelector('#figure-empty').hidden=matched!==0;
    clear.disabled=input.value.length===0;
    count.value=value ? matched+' of '+total+' figures' : total+' figures';
    if(updateURL){
      const url=new URL(location.href);
      if(value)url.searchParams.set('q',value);else url.searchParams.delete('q');
      try {history.replaceState(null,'',url);} catch {}
    }
  }
  function restore(){input.value=new URL(location.href).searchParams.get('q')||'';filter(false);}
  form.addEventListener('input',()=>filter(true));
  form.addEventListener('submit',e=>e.preventDefault());
  function preserveSearch(event) {
    const paper = event.target.closest('a.figure-preview');
    if (!paper) return;
    const url = new URL(paper.href);
    url.searchParams.set('from','figures');
    if (input.value.trim()) url.searchParams.set('q',input.value.trim());
    else url.searchParams.delete('q');
    paper.href = url.href;
  }
  for (const event of ['click','auxclick','contextmenu']) {
    document.querySelector('#figure-groups').addEventListener(event,preserveSearch);
  }
  form.addEventListener('reset',e=>{e.preventDefault();input.value='';filter(true);input.focus();});
  window.addEventListener('popstate',restore);
  restore();form.hidden=false;
})();
