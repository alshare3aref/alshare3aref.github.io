(function(){
var root=document.getElementById('tslider'); if(!root) return;
var tr=root.querySelector('.tsl-track'), sl=root.querySelectorAll('.tsl'), dots=root.querySelector('.tsl-dots'), n=sl.length, cur=0, paused=false, idle=0;
for(var i=0;i<n;i++){(function(i){var b=document.createElement('button');b.type='button';b.setAttribute('role','tab');b.setAttribute('aria-label','شريحة '+(i+1));b.onclick=function(){go(i);idle=Date.now();};dots.appendChild(b);})(i);}
function mark(){var b=dots.children;for(var i=0;i<b.length;i++)b[i].className=i===cur?'on':'';}
var inst=/[?&]t=1/.test(location.search);
function go(i){cur=(i+n)%n;var step=sl[0].offsetWidth+14,dir=getComputedStyle(tr).direction==='rtl'?-1:1;tr.scrollTo({left:dir*cur*step,behavior:inst?'auto':'smooth'});mark();}
tr.addEventListener('scroll',function(){var w=tr.clientWidth||1;var k=Math.round(Math.abs(tr.scrollLeft)/(w+14));if(k>=0&&k<n&&k!==cur){cur=k;mark();}},{passive:true});
function hold(){paused=true;idle=Date.now();}
['touchstart','pointerdown','mouseenter','focusin'].forEach(function(e){root.addEventListener(e,hold,{passive:true});});
['touchend','touchcancel','mouseleave','focusout'].forEach(function(e){root.addEventListener(e,function(){idle=Date.now();paused=false;},{passive:true});});
setInterval(function(){if(paused||document.hidden)return;if(Date.now()-idle<4000)return;go(cur+1);},2000);
mark();
})();
