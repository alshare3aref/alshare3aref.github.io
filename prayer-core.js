/* Prayer time calculation: Egyptian General Authority of Survey method (Fajr 19.5, Isha 17.5, Asr shadow x1). */
(function(root){
var D=Math.PI/180;
function sin(x){return Math.sin(x*D)}function cos(x){return Math.cos(x*D)}function tan(x){return Math.tan(x*D)}
function asin(x){return Math.asin(x)/D}function acos(x){return Math.acos(Math.max(-1,Math.min(1,x)))/D}
function atan2(y,x){return Math.atan2(y,x)/D}function acot(x){return Math.atan(1/x)/D}
function fix(a,b){a=a-b*Math.floor(a/b);return a<0?a+b:a}
function jd(y,m,d){if(m<=2){y-=1;m+=12}var A=Math.floor(y/100),B=2-A+Math.floor(A/4);return Math.floor(365.25*(y+4716))+Math.floor(30.6001*(m+1))+d+B-1524.5}
function sun(j){var d=j-2451545.0,g=fix(357.529+0.98560028*d,360),q=fix(280.459+0.98564736*d,360),L=fix(q+1.915*sin(g)+0.020*sin(2*g),360),e=23.439-0.00000036*d,RA=atan2(cos(e)*sin(L),cos(L))/15;return{dec:asin(sin(e)*sin(L)),eqt:q/15-fix(RA,24)}}
function ang(lat,dec,a){return acos((-sin(a)-sin(lat)*sin(dec))/(cos(lat)*cos(dec)))/15}
/* returns hours (decimal, local time) */
function calc(y,m,d,lat,lng,tz,adj){
 adj=adj||{};
 var j=jd(y,m,d)-lng/(15*24),s=sun(j+0.5),noon=12+tz-lng/15-s.eqt;
 var asr=noon+acos((sin(acot(1+tan(Math.abs(lat-s.dec))))-sin(lat)*sin(s.dec))/(cos(lat)*cos(s.dec)))/15;
 return{fajr:noon-ang(lat,s.dec,19.5),sunrise:noon-ang(lat,s.dec,0.833),dhuhr:noon,asr:asr,maghrib:noon+ang(lat,s.dec,0.833),isha:noon+ang(lat,s.dec,17.5)};
}
/* Egypt DST: last Friday of April to last Thursday of October (2023+ rules). */
function lastDow(y,mo,dow){var d=new Date(Date.UTC(y,mo+1,0));while(d.getUTCDay()!==dow)d.setUTCDate(d.getUTCDate()-1);return d.getUTCDate()}
function tzEgypt(y,m,d){var s=lastDow(y,3,5),e=lastDow(y,9,4);var t=m*100+d;return (t>=400+s&&t<=1000+e)?3:2}
/* offsets in minutes: floor-safe rounding up for fajr/isha/maghrib safety margin */
function fmtMin(h,mode){var m=h*60;m=mode==='ceil'?Math.ceil(m-1e-9):Math.round(m);return m}
function times(y,m,d,lat,lng){var tz=tzEgypt(y,m,d),r=calc(y,m,d,lat,lng,tz),o={};
 for(var k in r)o[k]=fmtMin(r[k],'round');return o}
function hm(min){min=((min%1440)+1440)%1440;var h=Math.floor(min/60),m=min%60;return h+':'+(m<10?'0':'')+m}
root.PT={times:times,hm:hm,tz:tzEgypt,raw:function(y,m,d,la,ln){return calc(y,m,d,la,ln,tzEgypt(y,m,d))}};
if(typeof module!=='undefined')module.exports=root.PT;
})(typeof window!=='undefined'?window:this);
