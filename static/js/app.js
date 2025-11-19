(function(){
  const key='theme';
  const html=document.documentElement;
  const saved=localStorage.getItem(key);
  if(saved){ html.setAttribute('data-theme', saved); }
  document.addEventListener('click', (e)=>{
    const t=e.target.closest('[data-action="theme"]');
    if(t){
      const next = html.getAttribute('data-theme')==='light' ? 'dark' : 'light';
      html.setAttribute('data-theme', next);
      localStorage.setItem(key,next);
    }
  });
  document.addEventListener('click',(e)=>{
    const t=e.target.closest('[data-tab]');
    if(!t) return;
    const name=t.dataset.tab;
    document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
    t.classList.add('active');
    document.querySelectorAll('[data-panel]').forEach(p=>{
      p.classList.toggle('hidden', p.dataset.panel!==name);
    });
  });
})();

// Page transitions
(function(){
  const root = document.getElementById('page-root');
  if(root){ root.classList.add('page-anim'); }
  function shouldIntercept(a){
    if(!a) return false;
    if(a.target && a.target!=='') return false;
    const href = a.getAttribute('href')||'';
    if(href.startsWith('#') || href.startsWith('javascript:')) return false;
    const url = new URL(href, window.location.href);
    return url.origin === window.location.origin;
  }
  document.addEventListener('click', (e)=>{
    const a = e.target.closest('a');
    if(!shouldIntercept(a)) return;
    e.preventDefault();
    if(root){ root.classList.add('fade-out'); }
    setTimeout(()=>{ window.location.assign(a.href); }, 160);
  }, true);
})();





// Global lateral sidebar
(function(){
  const btn = document.getElementById('menu-toggle');
  const aside = document.getElementById('side-nav');
  const backdrop = document.getElementById('backdrop');
  if(!btn || !aside || !backdrop) return;
  function open(){ aside.setAttribute('aria-hidden','false'); backdrop.hidden=false; btn.setAttribute('aria-expanded','true'); }
  function close(){ aside.setAttribute('aria-hidden','true'); backdrop.hidden=true; btn.setAttribute('aria-expanded','false'); }
  btn.addEventListener('click', (e)=>{ e.stopPropagation(); aside.getAttribute('aria-hidden')==='true' ? open() : close(); });
  backdrop.addEventListener('click', close);
  window.addEventListener('keydown', (e)=>{ if(e.key==='Escape') close(); });
  // Close on internal navigation
  aside.addEventListener('click', (e)=>{
    const a=e.target.closest('a'); if(!a) return;
    close();
  });
})();
