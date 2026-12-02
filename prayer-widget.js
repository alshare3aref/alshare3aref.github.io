(function(){
var box=document.getElementById('ptHome');if(!box||!window.PT)return;
var NM=['الفجر','الظهر','العصر','المغرب','العشاء'],KS=['fajr','dhuhr','asr','maghrib','isha'];
var W=['القاهرة','الجيزة','الإسكندرية','الدقهلية','الشرقية','القليوبية','الغربية','أسيوط','سوهاج','أسوان'];
function cairoNow(){var p={};new Intl.DateTimeFormat('en-US',{timeZone:'Africa/Cairo',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',hour12:false}).formatToParts(new Date()).forEach(function(x){p[x.type]=+x.value});return p}
function f12(min){var h=Math.floor(min/60)%24,m=min%60,s=h>=12?'م':'ص';h=h%12;if(h===0)h=12;return h+':'+(m<10?'0':'')+m+' '+s}
var n=cairoNow(),h='<thead><tr><th>المحافظة</th>'+NM.map(function(x){return'<th>'+x+'</th>'}).join('')+'</tr></thead><tbody>';
W.forEach(function(name){var c=window.EG_CITIES.filter(function(x){return x.n===name})[0];if(!c)return;var t=PT.times(n.year,n.month,n.day,c.lat,c.lng);h+='<tr><td>'+name+'</td>'+KS.map(function(k){return'<td>'+f12(t[k])+'</td>'}).join('')+'</tr>'});
box.querySelector('table').innerHTML=h+'</tbody>';
})();
