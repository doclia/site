/* Les exemples de /go restent dans la page. La provenance est traitée par provenance.js. */
(() => {
  'use strict';
  const $ = (s, root=document) => root.querySelector(s);
  const $$ = (s, root=document) => Array.from(root.querySelectorAll(s));
  const watch = $('#projection'), panel = $('#exemple'), viewer = $('#photo');
  const demos = new Map($$('[data-open]').map(a => [a.dataset.open,a]));
  const screen = $('#ecran'), place = $('#experience'), frame = $('#cadrage');
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const portrait = () => matchMedia('(orientation: portrait)').matches;
  const watchLink = demos.get('film');
  watchLink.href = portrait() ? '/cinema/demain-9x16.mp4' : '/cinema/demain-16x9.mp4';
  if (typeof panel.showModal !== 'function') return;
  let active='', returnTo=null, resetDemo=()=>{}, isNew=false;
  const live = (id, info) => {const e=$(id);if(e) e.textContent=info};
  function showPhoto(btn) {
    const pic=document.createElement('img');
    pic.alt=btn.dataset.caption || btn.textContent.trim().replace(/Ouvrir$/,'').trim();
    pic.src=btn.dataset.img;
    pic.onload=()=>pic.classList.toggle('portrait',pic.naturalHeight>pic.naturalWidth);
    frame.replaceChildren(pic);
    frame.classList.remove('enlarged');
    $('#scale').textContent='Agrandir la capture';
    live('#nom-photo',pic.alt);
    viewer.showModal();
    frame.scrollTop=frame.scrollLeft=0;
  }
  $('#scale').addEventListener('click',()=>{
    const full=frame.classList.toggle('enlarged');
    $('#scale').textContent=full?'Voir en entier':'Agrandir la capture';
    frame.scrollTop=frame.scrollLeft=0;
  });
  viewer.addEventListener('close',()=>frame.replaceChildren());

  function openFilm(play){
    const tall=portrait(), base='/cinema/demain-'+(tall?'9x16':'16x9');
    watch.className='player '+(tall?'portrait':'wide');
    const movie=document.createElement('video');
    movie.playsInline=true;
    movie.controls=true;
    movie.preload='none';
    movie.setAttribute('aria-label','Demain, dès l’aube… · 1 minute 30');
    movie.poster=base+'.webp';
    const track=document.createElement('track');
    track.kind='captions';track.label='Français';track.srclang='fr';
    track.default=true;track.src=base+'.fr.vtt';
    movie.src=base+'.mp4';
    movie.append(track);
    $('#transcription').href=base+'.fr.txt';
    screen.replaceChildren(movie);
    watch.showModal();
    if (play) movie.play().catch(()=>{ /* Les commandes natives restent accessibles. */ });
  }
  function stopMovie(v){
    if (!v) return;
    v.pause();
    v.removeAttribute('src');
    v.replaceChildren();
    v.load();
  }

  function playCut(host){
    host.classList.remove('joue','fixe');
    if(reduced() || navigator.connection?.saveData) {
      host.classList.add('fixe');return;
    }
    void host.offsetWidth;
    host.classList.add('joue');
  }
  const trip=$('.trucage');
  const replay=$('.replay',trip);
  replay.hidden=false;
  const preroll=new Image();
  function begin(){
    if(!trip.isConnected)return;
    if(!active && !location.hash)playCut(trip);
  }
  replay.addEventListener('click',()=>playCut(trip));
  if(!reduced() && !navigator.connection?.saveData){
    preroll.src='/cinema/go/feuille.webp';
    const images=[preroll,...$$('.passage img',trip)];
    Promise.all(images.map(i=>typeof i.decode==='function'?i.decode():Promise.resolve())).then(begin,()=>trip.classList.add('fixe'));
  }else trip.classList.add('fixe');
  function voiceDemo(root){
    const audio=$('audio',root),line=$('.ligne',root),btn=$('[data-act=lire]',root);
    const stop=$('[data-act=stop]',root),status=$('#etat-voix',root);
    const normal=status.textContent;
    let playing=false;
    const finish=(reason='')=>{
      playing=false;
      audio.pause();
      line.classList.remove('now');
      btn.textContent=reason?'Réessayer':'Écouter';
      stop.hidden=true;
      status.textContent=reason||normal;
    }
    const error=()=>finish('Lecture indisponible. Le texte complet est affiché ci-dessus.');
    audio.addEventListener('ended',()=>finish());
    audio.addEventListener('error',error);
    audio.addEventListener('pause',()=>{
      if(playing&&!audio.ended){
        playing=false;
        btn.textContent='Reprendre';
        line.classList.remove('now');
      }
    });
    btn.addEventListener('click',()=>{
      if(playing){
        playing=false;
        audio.pause();
        btn.textContent='Reprendre';
        status.textContent='La lecture reprendra au début de la phrase.';
        line.classList.remove('now');
        return;
      }
      if(audio.error)audio.load();
      playing=true;
      btn.textContent='Pause';
      status.textContent=normal;
      line.classList.add('now');
      stop.hidden=false;
      audio.currentTime=0;
      audio.play().catch(e=>{if(playing&&e.name!=='AbortError')error()});
    });
    stop.addEventListener('click',()=>finish());
    return ()=>{audio.removeEventListener('error',error);finish();audio.removeAttribute('src');audio.load()};
  }
  function agendaDemo(root){
    const start=$('[data-act=chrono]',root), box=$('[data-act=cocher]',root);
    const out=$('#reste',root), status=$('#etat-devoir',root);
    let left=300000, end=0, timer=null;
    const halt=()=>{clearInterval(timer);timer=null};
    const draw=()=>{
      const seconds=Math.ceil(left/1000);
      out.textContent=Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');
      out.dateTime='PT'+seconds+'S';
      out.parentElement.style.setProperty('--reste',(left/3000)+'%');
    }
    const tick=()=>{
      left=Math.max(0,end-Date.now());draw();
      if (!left) {
        halt();start.textContent='Relancer';
        if(!box.checked)status.textContent='Cinq minutes écoulées. Tu peux continuer ou cocher ton devoir si tu as terminé.';
      }
    };
    start.addEventListener('click',()=>{
      if (timer!==null){tick(); halt();start.textContent=left?'Reprendre':'Relancer';return}
      if (!left)left=300000;
      end=Date.now()+left;
      timer=setInterval(tick,250);
      start.textContent='Pause';
      status.textContent=box.checked?'Le devoir reste coché.':'Tu peux cocher ton devoir quand tu as fini.';
      tick();
    });
    $('[data-act=zero]',root).addEventListener('click',()=>{
      halt();left=300000;draw();start.textContent='Démarrer';
      status.textContent=box.checked?'Le devoir reste coché.':'Le minuteur est prêt pour cinq minutes.';
    });
    box.addEventListener('change',()=>{
      status.textContent=box.checked?'Devoir coché. Le minuteur reste indépendant.':'Devoir à faire.';
    });
    return halt;
  }
  function render(key){
    resetDemo();resetDemo=()=>{};
    place.replaceChildren($('#demo-'+key).content.cloneNode(true));
    place.scrollTop=0;
    if(key==='scanner')playCut($('.scan-stage',place));
    if(key==='agenda')resetDemo=agendaDemo(place);
    if(key==='ecouter')resetDemo=voiceDemo(place);
  }
  function stage(step){
    for(const n of $$('[data-step]',place))n.hidden=n.dataset.step!==step;
    const next=$('[data-step='+step+']',place);
    const focus=$('button',next) || next;
    if(focus===next)focus.tabIndex=-1;
    focus.focus({preventScroll:true});
    place.scrollTop=0;
  }
  place.addEventListener('click',event=>{
    const b=event.target.closest('button');
    if(!b)return;
    if(b.dataset.img){showPhoto(b);return}
    if(b.dataset.folder){
      for(const f of $$('[data-folder]',place))f.setAttribute('aria-pressed',String(f===b));
      for(const list of $$('[data-course]',place))list.hidden=list.dataset.course!==b.dataset.folder;
      const item=$('[data-course]:not([hidden]) .course',place);
      item.focus({preventScroll:true});item.scrollIntoView({block:'nearest'});
      return;
    }
    switch(b.dataset.act) {
      case 'replay':playCut($('.scan-stage',place));break;
      case 'convertir':{
        stage('b');
        const answer=$('#reponse',place);
        answer.focus({preventScroll:true});answer.select();break;
      }
      case 'creer':stage('b');break;
      case 'ouvrir':stage('c');showPhoto($('[data-step=c] [data-img]',place));break;
      case 'reset':render(active);$('button',place)?.focus({preventScroll:true});break;
      case 'comparer':{
        const v=$('.compare',place);
        v.hidden=!v.hidden;
        b.textContent=v.hidden?'Voir la reformulation':'Masquer la reformulation';
        b.setAttribute('aria-expanded',String(!v.hidden));
        if(!v.hidden){v.tabIndex=-1;v.focus({preventScroll:true});v.scrollIntoView({block:'nearest'})}
        else place.scrollTop=0;
        break;
      }
    }
  });
  function exit(update=true){
    if(!active)return;
    const previous=active, opener=returnTo;
    active='';returnTo=null;
    if(viewer.open)viewer.close();
    if(panel.open)panel.close();
    if(watch.open)watch.close();
    resetDemo();resetDemo=()=>{};
    place.replaceChildren();
    stopMovie($('video',screen));
    screen.replaceChildren();
    if (update && location.hash==='#'+previous) {
      if(isNew && history.state?.goDemo===previous)history.back();
      else {
        const clean=new URL(location.href);
        clean.hash='';
        try{history.replaceState(null,'',clean.href)}
        catch{location.replace('#')}
      }
    }
    isNew=false;
    opener?.focus({preventScroll:true});
  }
  function enter(key, from=null){
    if(active)exit(false);
    const source=demos.get(key);
    if(!source)return;
    active=key;
    returnTo=from;
    if(from){
      try{history.pushState({goDemo:key},'','#'+key);isNew=true}
      catch {isNew=false;location.replace('#'+key)}
    }
    if(key==='film'){openFilm(!!from);return}
    panel.dataset.exemple=key;
    live('#matiere','Démo · '+source.dataset.subject);
    live('#nom-demo',$('.label',source).textContent);
    live('#exemple [data-try]',source.dataset.action);
    render(key);
    panel.showModal();
    place.scrollTop=0;
  }
  for(const [key,a] of demos){
    a.addEventListener('click',e=>{
      if(e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0)return;
      e.preventDefault();enter(key,a);
    });
  }
  for(const dialog of [panel,viewer,watch]){
    const close=()=>dialog===viewer?dialog.close():exit();
    $('[data-dismiss]',dialog).addEventListener('click',close);
    dialog.addEventListener('cancel',e=>{e.preventDefault();close()});
    dialog.addEventListener('click',e=>{
      if(e.target!==dialog)return;
      const r=dialog.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close();
    });
  }
  function follow(){
    const key=location.hash.slice(1);
    if(active===key)return;
    if(active)exit(false);
    if(demos.has(key))enter(key);
  }
  addEventListener('hashchange',follow);
  addEventListener('pagehide',()=>{if(active)exit(false)});
  addEventListener('pageshow',follow);
  follow();
})();
