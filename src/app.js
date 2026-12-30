(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const root = document.documentElement;
  const preview = $('preview');
  const cover = document.querySelector('.cover');
  const lightImage = cover && cover.src;
  let english = false, dark = matchMedia('(prefers-color-scheme: dark)').matches;
  const pick = (zh, en) => english ? en : zh;

  const compact = matchMedia('(max-width: 600px)');
  function setBanner() {
    if(cover) cover.src=compact.matches?(dark?cover.dataset.mobileDark:cover.dataset.mobile):(dark?cover.dataset.dark:lightImage);
  }
  if(cover) compact.addEventListener('change',setBanner);
  function theme() {
    root.classList.toggle('dark',dark);
    for (const b of document.querySelectorAll('.tone')) {
      b.textContent = b.closest('#preview') ? (dark?'浅色':'深色') : dark?pick('浅色','Light'):pick('深色','Dark');
      b.setAttribute('aria-label', b.textContent + (b.closest('#preview') ? '模式' : pick('模式',' theme')));
    }
    setBanner();
  }
  document.querySelectorAll('.tone').forEach(b=>b.onclick=()=>{dark=!dark;theme()});
  theme();

  const ring = $('dial');
  const lights = [];
  const xy = (i,r) => [r*Math.sin(i*Math.PI/3), -r*Math.cos(i*Math.PI/3)];
  const path = a => a.map(i=>xy(i,115).join(',')).join(' ');
  let ticks = '';
  for(let i=0;i<72;i++){
    ticks += 'M'+ xy(i/12, i%6 === 0 ? 143:149).join(',')+'L'+xy(i/12,154).join(',');
  }
  $('ticks').setAttribute('d',ticks);

  // The four-point task has six starts, two directions and two middle step sizes.
  // This is a stimulus demonstration, never an inference made by a trained model.
  const routes = [];
  for(let s=0;s<6;s++) for(const d of [1,-1]) for(const m of [2,1]) {
    routes.push([0,1,1+m,2+m].map(n=>(s+n*d+6)%6));
  }
  const fmt = a => a.map(x=>x+1).join(' · ');
  let round = 0, phase = 'example', response = [], active = -1, timers = [];
  function stop(){timers.forEach(clearTimeout);timers=[]}
  function example(){stop();phase='example';active=-1;response=[];round=0;draw()}
  function play(test,replay=false){
    stop(); response=[];active=-1;
    if (!replay) round = test ? (round+1+Math.floor(Math.random()*(routes.length-1)))%routes.length : 0;
    phase='watch'; draw();
    const later = (ms,fn) => timers.push(setTimeout(fn,ms));
    routes[round].forEach((x,i)=>{
      later(350+650*i,()=>{active=x;draw()});
      later(850+650*i,()=>{active=-1;draw()});
    });
    later(2900,()=>{phase='wait';draw()});
    later(3780,()=>{
      phase=test?'answer':'example';draw();
    });
  }
  function draw(){
    const seq=routes[round], done=phase==='done', base=phase==='example';
    const answering=phase==='answer', waiting=phase==='watch'||phase==='wait';
    const visible=done||base ? seq:answering?response:active===-1?[]:[active];
    ring.dataset.phase = phase;
    ring.setAttribute('aria-label',pick('圆周六个位置，顶部为 1，按顺时针编号','Six positions numbered clockwise from the top'));
    $('wash').style.display=base?'':'none';
    $('trail').setAttribute('points',path(visible));
    lights.forEach((b,i)=>{
      const on=visible.includes(i);
      b.disabled=!answering;
      b.classList.toggle('on',on);
      b.classList.toggle('first',on && !waiting && i===visible[0]);
      b.setAttribute('aria-label',pick('位置 ','Position ')+(i+1)+(on?pick('，点亮',', lit'):''));
    });
    const status=$('status');
    if(base) status.textContent=pick('点亮顺序　','Path　')+fmt(seq);
    else if(phase==='watch') status.textContent=pick('记住四次闪光','Remember the four flashes');
    else if(phase==='wait') status.textContent=pick('稍等一下…','Wait a moment…');
    else if(answering) status.textContent=pick('按顺序点灯　','Tap in order　')+response.length+' / 4'+(response.length?'　'+fmt(response):'');
    else if(response.every((v,i)=>v===seq[i])) status.textContent=pick('完全正确！　','Correct!　')+fmt(seq);
    else status.textContent=pick('原路径 ','Original ')+fmt(seq)+pick('　你点了 ','　Yours ')+fmt(response);
    $('play').disabled=waiting;
    $('play').textContent=done ? pick('再试一次','Try again'):answering?pick('重看这次','Replay'):pick('试着记一次','Try a route');
    $('again').textContent=base?pick('播放示例','Play example'):pick('返回示例','Back to example');
  }
  for(let i=0;i<6;i++){
    const b=document.createElement('button'), [x,y]=xy(i,115);
    b.type='button';b.className='light';b.style.left=(50+x/3.3)+'%';b.style.top=(50+y/3.3)+'%';
    const num=document.createElement('span');num.textContent=i+1;b.append(num);
    b.onclick=()=>{if(phase!=='answer')return;response.push(i);if(response.length===4)phase='done';draw()};
    lights.push(b);$('lights').append(b);
  }
  $('play').onclick=()=>play(true,phase==='answer');
  $('again').onclick=()=>phase==='example'?play(false):example();
  $('lang').onclick=()=>{
    english=!english; root.lang=english?'en':'zh-CN';
    $('lang').textContent=pick('EN','中文');
    $('lang').setAttribute('aria-label',pick('Switch to English','切换至中文'));
    theme();draw();
  };
  draw();

  if(preview) {
    function view(mode,anchor){
      if(mode==='gh') example();
      preview.querySelector('.tone').hidden=mode==='web';
      $('site').hidden=mode!=='web';$('readme').hidden=mode!=='gh';
      document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===mode)));
      if(anchor && $(anchor)) $(anchor).scrollIntoView();
      else window.scrollTo(0,0);
    }
    document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>view(b.dataset.view));
    document.querySelectorAll('#readme a[href^="#"]').forEach(a=>a.onclick=e=>{
      e.preventDefault();view('web',a.hash==='#home'?null:a.hash.slice(1));
    });
    if(location.hash && $(location.hash.slice(1))) view('web',location.hash.slice(1));
  }
})();
