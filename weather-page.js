(function(){
var C=window.EG_CITIES,sel=document.getElementById('wxCity'),DATA=null;
C.forEach(function(c,i){var o=document.createElement('option');o.value=i;o.textContent=c.n;sel.appendChild(o)});
var sv=null;try{sv=localStorage.getItem('wxCity')}catch(e){}sel.value=sv&&C[sv]?sv:0;
var DAYS=['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
function cond(c){if(c===0)return'صافي';if(c===1)return'غالبًا صافي';if(c===2)return'غيوم متفرقة';if(c===3)return'غائم';if(c===45||c===48)return'شبورة';if(c>=51&&c<=57)return'رذاذ';if(c>=61&&c<=67)return'أمطار';if(c>=71&&c<=77)return'ثلوج';if(c>=80&&c<=82)return'زخات أمطار';if(c===95||c>=96)return'عواصف رعدية';return'متقلب'}
function r(x){return Math.round(x)}
function render(){
 if(!DATA)return;var i=+sel.value,d=Array.isArray(DATA)?DATA[i]:DATA,c=C[i],dl=d.daily;
 document.getElementById('wxNow').innerHTML='<span>'+c.n+'</span><b>'+r(d.current.temperature_2m)+'°</b><span>'+cond(d.current.weather_code)+'</span><small>العظمى '+r(dl.temperature_2m_max[0])+'° · الصغرى '+r(dl.temperature_2m_min[0])+'° · احتمال المطر '+(dl.precipitation_probability_max[0]||0)+'% · الرياح '+r(d.current.wind_speed_10m)+' كم/س</small>';
 var h='';for(var k=0;k<dl.time.length;k++){var t=dl.time[k].split('-'),w=new Date(Date.UTC(+t[0],+t[1]-1,+t[2])).getUTCDay();h+='<div class="pt-card'+(k===0?' on':'')+'"><span>'+(k===0?'اليوم':DAYS[w])+'</span><b>'+r(dl.temperature_2m_max[k])+'° / '+r(dl.temperature_2m_min[k])+'°</b><small>'+cond(dl.weather_code[k])+' · مطر '+(dl.precipitation_probability_max[k]||0)+'%</small></div>'}
 document.getElementById('wxDays').innerHTML=h;
 var a='<thead><tr><th>المحافظة</th><th>الآن</th><th>العظمى</th><th>الصغرى</th><th>الحالة</th><th>احتمال المطر</th></tr></thead><tbody>';
 C.forEach(function(cc,j){var x=DATA[j];a+='<tr'+(j===i?' class="me"':'')+'><td>'+cc.n+'</td><td>'+r(x.current.temperature_2m)+'°</td><td>'+r(x.daily.temperature_2m_max[0])+'°</td><td>'+r(x.daily.temperature_2m_min[0])+'°</td><td>'+cond(x.daily.weather_code[0])+'</td><td>'+(x.daily.precipitation_probability_max[0]||0)+'%</td></tr>'});
 document.getElementById('wxAll').innerHTML=a+'</tbody>';
}
sel.addEventListener('change',function(){try{localStorage.setItem('wxCity',sel.value)}catch(e){}render()});
var u='https://api.open-meteo.com/v1/forecast?latitude='+C.map(function(c){return c.lat}).join(',')+'&longitude='+C.map(function(c){return c.lng}).join(',')+'&current=temperature_2m,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Africa%2FCairo&forecast_days=5';
function load(){fetch(u).then(function(x){if(!x.ok)throw 0;return x.json()}).then(function(j){DATA=j;var t=new Date();document.getElementById('wxStamp').textContent='آخر تحديث: '+new Intl.DateTimeFormat('ar-EG',{timeZone:'Africa/Cairo',hour:'numeric',minute:'2-digit'}).format(t);render()}).catch(function(){if(!DATA)document.getElementById('wxNow').innerHTML='<p class="mnote">تعذر تحميل التوقعات الآن. اطلع على النشرة الرسمية بالأسفل.</p>'})}
load();setInterval(load,600000);
})();
