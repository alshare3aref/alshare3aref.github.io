(function(){
var NM=['الفجر','الشروق','الظهر','العصر','المغرب','العشاء'],KS=['fajr','sunrise','dhuhr','asr','maghrib','isha'];
var AR='٠١٢٣٤٥٦٧٨٩';
function cairoNow(){var p={};new Intl.DateTimeFormat('en-US',{timeZone:'Africa/Cairo',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',hour12:false}).formatToParts(new Date()).forEach(function(x){p[x.type]=+x.value});if(p.hour===24)p.hour=0;return p}
function f12(min){min=((min%1440)+1440)%1440;var h=Math.floor(min/60),m=min%60,s=h>=12?'م':'ص';h=h%12;if(h===0)h=12;return h+':'+(m<10?'0':'')+m+' '+s}
function addDay(y,m,d,n){var t=new Date(Date.UTC(y,m-1,d+n));return[t.getUTCFullYear(),t.getUTCMonth()+1,t.getUTCDate()]}
var DAYS=['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'],MON=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
function dlabel(y,m,d){var w=new Date(Date.UTC(y,m-1,d)).getUTCDay();return DAYS[w]+' '+d+' '+MON[m-1]}
var C=window.EG_CITIES,sel=document.getElementById('ptCity');
C.forEach(function(c,i){var o=document.createElement('option');o.value=i;o.textContent=c.n;sel.appendChild(o)});
var saved=null;try{saved=localStorage.getItem('ptCity')}catch(e){}
sel.value=saved&&C[saved]?saved:0;
function T(c,y,m,d){return PT.times(y,m,d,c.lat,c.lng)}
function render(){
 var n=cairoNow(),c=C[sel.value],t=T(c,n.year,n.month,n.day),nowMin=n.hour*60+n.minute;
 document.getElementById('ptDate').textContent=dlabel(n.year,n.month,n.day)+' '+n.year;
 var nextI=-1,i;for(i=0;i<6;i++){if(i===1)continue;if(t[KS[i]]>nowMin){nextI=i;break}}
 var nx=document.getElementById('ptNext');
 if(nextI<0){var a=addDay(n.year,n.month,n.day,1),t2=T(c,a[0],a[1],a[2]);var diff=1440-nowMin+t2.fajr;nx.innerHTML='الصلاة القادمة: <b>الفجر</b> '+f12(t2.fajr)+'<small>بعد '+Math.floor(diff/60)+' ساعة و'+(diff%60)+' دقيقة · '+c.n+'</small>'}
 else{var diff2=t[KS[nextI]]-nowMin;nx.innerHTML='الصلاة القادمة: <b>'+NM[nextI]+'</b> '+f12(t[KS[nextI]])+'<small>بعد '+(diff2>=60?Math.floor(diff2/60)+' ساعة و':'')+(diff2%60)+' دقيقة · '+c.n+'</small>'}
 var h='';for(i=0;i<6;i++){h+='<div class="pt-card'+(i===nextI?' on':'')+'"><span>'+NM[i]+'</span><b>'+f12(t[KS[i]])+'</b>'+(i===1?'<small>ليست صلاة</small>':'')+'</div>'}
 document.getElementById('ptCards').innerHTML=h;
 var all='<thead><tr><th>المحافظة</th>'+NM.map(function(x){return'<th>'+x+'</th>'}).join('')+'</tr></thead><tbody>';
 C.forEach(function(cc,k){var tt=T(cc,n.year,n.month,n.day);all+='<tr'+(k==sel.value?' class="me"':'')+'><td>'+cc.n+'</td>'+KS.map(function(x){return'<td>'+f12(tt[x])+'</td>'}).join('')+'</tr>'});
 document.getElementById('ptAll').innerHTML=all+'</tbody>';
 var wk='<thead><tr><th>اليوم</th>'+NM.map(function(x){return'<th>'+x+'</th>'}).join('')+'</tr></thead><tbody>';
 for(i=0;i<7;i++){var dd=addDay(n.year,n.month,n.day,i),tw=T(c,dd[0],dd[1],dd[2]);wk+='<tr><td>'+dlabel(dd[0],dd[1],dd[2])+'</td>'+KS.map(function(x){return'<td>'+f12(tw[x])+'</td>'}).join('')+'</tr>'}
 document.getElementById('ptWeek').innerHTML=wk+'</tbody>';
 document.getElementById('ptWeekCity').textContent='· '+c.n;
}
sel.addEventListener('change',function(){try{localStorage.setItem('ptCity',sel.value)}catch(e){}render()});
render();setInterval(render,30000);
})();
