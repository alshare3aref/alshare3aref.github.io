(function(){
var CAP={'1H':45,'2H':90,'ET1':105,'ET2':120};
function fmt(c,sc){var s=sc.split('-');return s[1]+'-'+s[0];}
function tick(){
  document.querySelectorAll('.mc.live').forEach(function(c){
    var el=c.querySelector('.mc-min'); if(!el) return;
    var ph=c.dataset.phase, m=parseInt(c.dataset.min,10), a=Date.parse(c.dataset.asof);
    if(isNaN(m)||isNaN(a)||!ph){el.textContent='';return;}
    var el_=Date.now()-a; if(ph==='HT'){el.textContent=el_>18*60000?'':' استراحة';return;}
    var v=m+Math.floor(Math.min(el_,20*60000)/60000), cap=CAP[ph]||90;
    el.textContent=v>cap?(" "+cap+"+"+"'"):(" "+v+"'");
  });
}
var sig=function(){return Array.prototype.map.call(document.querySelectorAll('.mc[data-id]'),function(c){return c.dataset.id+c.dataset.st}).join(',')};
function refresh(){
  fetch('/matches_live.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(j){
    var changed=false;
    j.matches.forEach(function(m){
      document.querySelectorAll('.mc[data-id="'+m.id+'"]').forEach(function(c){
        if(c.dataset.st!==m.status){changed=true;return;}
        c.dataset.min=m.min==null?'':m.min;c.dataset.phase=m.phase||'';c.dataset.asof=m.asof||'';
        var sc=c.querySelector('.mc-sc'); if(sc&&m.score) sc.textContent=fmt(c,m.score);
        var ex=c.querySelector('.mc-extra'); if(ex&&m.status==='live') ex.textContent=[m.note,m.asof_txt].filter(Boolean).join(' · ');
      });
    });
    if(changed){
      fetch(location.pathname+'?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.text()}).then(function(h){
        var d=new DOMParser().parseFromString(h,'text/html');
        ['#fixtures','#matches'].forEach(function(s){var n=d.querySelector(s),o=document.querySelector(s);if(n&&o)o.innerHTML=n.innerHTML;});
        tick();
      });
    }
    tick();
  }).catch(function(){});
}
function wx(){fetch('/weather.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(j){
  document.querySelectorAll('.wx-upd').forEach(function(e){e.textContent=j.stamp;});
  document.querySelectorAll('.wxh-s').forEach(function(e){e.textContent=j.short;});
  document.querySelectorAll('.wxh-t,.wxc-s').forEach(function(e){e.textContent=j.temp_main;});
  document.querySelectorAll('.wxc-t,.wx-title').forEach(function(e){e.textContent=j.title;});
}).catch(function(){});}
tick();setInterval(tick,1000);setInterval(refresh,30000);setInterval(wx,60000);
})();
