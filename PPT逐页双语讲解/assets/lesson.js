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
