(function(){
  var input=document.getElementById('q');
  var onlyq=document.getElementById('onlyq');
  var cards=[].slice.call(document.querySelectorAll('.page'));
  var stat=document.getElementById('stat');
  var total=cards.length;
  function run(){
    var q=(input?input.value:'').trim().toLowerCase();
    var qonly=onlyq&&onlyq.checked;
    var n=0;
    cards.forEach(function(c){
      var hit=(!q||c.textContent.toLowerCase().indexOf(q)>-1)&&(!qonly||c.getAttribute('data-quiz')==='1');
      c.classList.toggle('hide',!hit);
      if(hit) n++;
    });
    if(stat) stat.textContent=(q||qonly)? ('筛出 '+n+' / '+total+' 页'):('共 '+total+' 页 · 每页＝原页图＋英文原文＋中文对照＋讲解');
  }
  var t=null;
  if(input){
    input.addEventListener('input',function(){clearTimeout(t);t=setTimeout(run,80);});
    document.addEventListener('keydown',function(e){
      if(e.key==='/'&&document.activeElement!==input){e.preventDefault();input.focus();}
      if(e.key==='Escape'&&document.activeElement===input){input.value='';run();input.blur();}
    });
  }
  if(onlyq) onlyq.addEventListener('change',run);
  run();
})();

/* deep link: scroll to #pN after lazy images / layout settle */
(function(){
  function jump(){
    if(!location.hash) return;
    var id=location.hash.slice(1);
    try{ id=decodeURIComponent(id); }catch(e){}
    var el=document.getElementById(id);
    if(!el) return;
    if(el.classList.contains('hide')) el.classList.remove('hide');
    var go=function(){ var de=document.documentElement; var old=de.style.scrollBehavior; de.style.scrollBehavior='auto'; var y=el.getBoundingClientRect().top+(window.scrollY||de.scrollTop||0)-54; window.scrollTo(0, Math.max(0, y)); de.style.scrollBehavior=old; };
    go();
    [60,200,500,1000,1600].forEach(function(ms){ setTimeout(go, ms); });
    var imgs=[].slice.call(document.images||[]);
    imgs.forEach(function(im){
      if(im.getAttribute('loading')==='lazy' && !im.complete){
        im.addEventListener('load', function(){ setTimeout(go, 60); }, {once:true});
      }
    });
  }
  if(document.readyState==='complete') setTimeout(jump,0);
  else window.addEventListener('load', jump);
  window.addEventListener('hashchange', jump);
})();


/* return pill: after jumping here from a building name in the handbooks */
(function(){
  var KEY = 'wjjs_ret_v1';
  var map = {
    '外建史2_两天冲刺复习.html': {h: '../外建史2_两天冲刺复习.html', lab: '\u2190 \u8fd4\u56de\u4e24\u5929\u51b2\u523a'},
    '外建史2_按题型复习清单.html': {h: '../外建史2_按题型复习清单.html', lab: '\u2190 \u8fd4\u56de\u6309\u9898\u578b\u6e05\u5355'}
  };
  function saved(){
    try{
      var s = JSON.parse(sessionStorage.getItem(KEY) || 'null');
      if(s && s.f && s.t && Date.now() - s.t < 6 * 3600 * 1000) return s;
    }catch(e){}
    return null;
  }
  function mount(){
    if(document.getElementById('backHandbook')) return;
    var s = saved();
    if(!location.hash && !s) return;
    var info = (s && map[s.f]) || map['外建史2_两天冲刺复习.html'];
    var a = document.createElement('a');
    a.id = 'backHandbook';
    a.className = 'backhand';
    a.href = info.h;
    a.textContent = info.lab;
    a.title = '\u56de\u5230\u521a\u624d\u90a3\u4e00\u9875\u7684\u4f4d\u7f6e';
    a.addEventListener('click', function(){
      var cur = saved();
      try{
        sessionStorage.setItem('wjjs_go_v1', JSON.stringify({
          f: (cur && cur.f) || '外建史2_两天冲刺复习.html',
          y: cur ? cur.y : 0,
          t: Date.now()
        }));
      }catch(e){}
    });
    document.body.appendChild(a);
  }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount);
  else mount();
  window.addEventListener('pageshow', mount);
})();
