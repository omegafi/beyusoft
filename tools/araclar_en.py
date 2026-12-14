"""İngilizce gün araçları (calculators/*.html). Her sayfanın Türkçe karşılığı "tr" alanında."""

PAGES_EN = [
  dict(slug="days-between-dates", tr="iki-tarih-arasi-kac-gun",
       title="Days between two dates: day counter",
       short="Days between two dates",
       short_d="Days, weeks, months and weekdays",
       desc="Count the days, weeks, months and weekdays between two dates instantly. Free, no sign-up.",
       h1="How many days between two dates?",
       lead="Pick a start and an end date to see the days, weeks, months and weekdays in between.",
       ct="site-days-between",
       tool="""
<div class="tool">
  <div class="fields">
    <div><label for="a">Start date</label><input type="date" id="a"></div>
    <div><label for="b">End date</label><input type="date" id="b"></div>
  </div>
  <label class="check"><input type="checkbox" id="inc"> Include the end date</label>
  <div class="result" aria-live="polite">
    <div class="big" id="n">0<small>days</small></div>
    <p class="sub" id="s"></p>
    <ul class="list" id="l"></ul>
  </div>
</div>""",
       script="""
var A=document.getElementById('a'),B=document.getElementById('b'),I=document.getElementById('inc');
var t=Gun.today(); A.value=Gun.iso(t); B.value=Gun.iso(new Date(t.getFullYear()+1,0,1));
function pl(n,w){return n+' '+w+(n===1?'':'s')}
function run(){
  var a=Gun.parse(A.value),b=Gun.parse(B.value); if(!a||!b) return;
  var back=b<a; if(back){var x=a;a=b;b=x;}
  var n=Gun.diff(a,b)+(I.checked?1:0), md=Gun.monthsDays(a,b), wd=Gun.weekdays(a,new Date(b.getFullYear(),b.getMonth(),b.getDate()+(I.checked?1:0)));
  document.getElementById('n').innerHTML=Gun.fmt(n)+'<small>'+(n===1?'day':'days')+'</small>';
  document.getElementById('s').textContent='From '+Gun.date(a)+' to '+Gun.date(b)+(back?' (dates were reversed, so we swapped them)':'')+'.';
  var ym=[md.y?pl(md.y,'year'):'',md.m?pl(md.m,'month'):'',pl(md.d,'day')].filter(Boolean).join(' ');
  document.getElementById('l').innerHTML=
    '<li><span>Weeks</span><b>'+pl(Math.floor(n/7),'week')+' '+pl(n%7,'day')+'</b></li>'+
    '<li><span>Months and days</span><b>'+ym+'</b></li>'+
    '<li><span>Weekdays (Mon–Fri)</span><b>'+Gun.fmt(wd)+'</b></li>'+
    '<li><span>Hours</span><b>'+Gun.fmt(n*24)+'</b></li>';
}
[A,B,I].forEach(function(e){e.addEventListener('input',run)}); run();""",
       body="""
<h2>How is it counted?</h2>
<p>The tool counts calendar days between the two dates: January 1 to January 2 is 1 day. Time of day and daylight saving changes don’t affect the result. If you want to count both the first and the last day of something (say, a 3-day trip), tick <b>Include the end date</b> and 1 day is added.</p>
<h2>Why count weekdays?</h2>
<p>Deadlines, leave and shipping times often count only Monday to Friday. The tool leaves out Saturdays and Sundays. It doesn’t remove public holidays; take those out yourself.</p>
<h2>Counting months</h2>
<p>The “Months and days” row counts calendar months: January 15 to March 15 is 2 months, and the number of days in between depends on how long the months are. The day count is always exact.</p>
"""),

  dict(slug="days-until-new-year", tr="yilbasina-kac-gun-kaldi",
       title="How many days until New Year? Live countdown",
       short="Days until New Year",
       short_d="Live countdown to the second",
       desc="See how many days, hours, minutes and seconds are left until New Year, live. It also shows how much of the year has passed.",
       h1="How many days until New Year?",
       lead="The time left until the new year, second by second, by your device’s clock.",
       ct="site-new-year",
       tool="""
<div class="tool">
  <div class="result" style="margin:0;padding:0;border:0" aria-live="off">
    <div class="big" id="n">0<small>days</small></div>
    <p class="sub" id="s"></p>
    <div class="units" id="u"></div>
    <ul class="list" id="l"></ul>
  </div>
</div>""",
       script="""
var t=Gun.today(), ny=new Date(t.getFullYear()+1,0,1), y0=new Date(t.getFullYear(),0,1);
var n=Gun.diff(t,ny), total=Gun.diff(y0,ny), past=Gun.diff(y0,t);
document.getElementById('n').innerHTML=Gun.fmt(n)+'<small>'+(n===1?'day':'days')+'</small>';
document.getElementById('s').textContent='The first day of '+ny.getFullYear()+' is '+Gun.date(ny)+'.';
Gun.tick(document.getElementById('u'),function(){return ny});
document.getElementById('l').innerHTML=
  '<li><span>Passed in '+t.getFullYear()+'</span><b>'+past+' / '+total+' days ('+(past/total*100).toLocaleString('en-US',{maximumFractionDigits:1})+'%)</b></li>'+
  '<li><span>Weeks left</span><b>'+Math.floor(n/7)+' weeks '+(n%7)+' days</b></li>'+
  '<li><span>Saturdays left</span><b>'+(function(){var c=0,d=new Date(t);for(var i=0;i<n;i++){if(d.getDay()===6)c++;d.setDate(d.getDate()+1)}return c})()+'</b></li>';""",
       body="""
<h2>How is the day count worked out?</h2>
<p>The calendar days from today to January 1 are counted. Today isn’t included, so on New Year’s Eve the counter goes from “1 day” to zero. The hour, minute and second boxes show the exact time left until midnight.</p>
<h2>How much of the year has passed?</h2>
<p>A year has 365 days, or 366 in a leap year (such as 2028). The days passed are divided by the days in the year, a handy way to see how much time is left for this year’s goals.</p>
"""),

  dict(slug="days-until-eid", tr="bayrama-kac-gun-kaldi",
       title="How many days until Eid? Eid al-Fitr and Eid al-Adha 2027",
       short="Days until Eid",
       short_d="Eid al-Fitr and Eid al-Adha",
       desc="See how many days are left until Eid al-Fitr and Eid al-Adha 2027, live. Dates follow Türkiye’s official religious calendar.",
       h1="How many days until Eid?",
       lead="Time left until Eid al-Fitr and Eid al-Adha. Dates follow the 2027 calendar of Türkiye’s Presidency of Religious Affairs (Diyanet).",
       ct="site-eid",
       tool="""
<div class="tool">
  <div class="row" role="group" aria-label="Choose Eid" id="tabs"></div>
  <div class="result" style="margin:0;padding:0;border:0">
    <div class="big" id="n">0<small>days</small></div>
    <p class="sub" id="s"></p>
    <div class="units" id="u"></div>
    <ul class="list" id="l"></ul>
  </div>
</div>""",
       script="""
// Diyanet 2027: Eid al-Fitr March 9–11 (eve March 8), Eid al-Adha May 16–19 (eve May 15).
var B=[
 {ad:'Eid al-Fitr',bas:'2027-03-09',gun:3,arefe:'2027-03-08',ek:'Ramadan starts on February 8, 2027.'},
 {ad:'Eid al-Adha',bas:'2027-05-16',gun:4,arefe:'2027-05-15',ek:''}
];
var t=Gun.today(), timer, tabs=document.getElementById('tabs');
var gelecek=B.filter(function(b){var s=Gun.parse(b.bas);return Gun.diff(t,new Date(s.getFullYear(),s.getMonth(),s.getDate()+b.gun))>0});
function show(b){
  [].forEach.call(tabs.children,function(x){x.setAttribute('aria-pressed',x.dataset.ad===b.ad)});
  var s=Gun.parse(b.bas), son=new Date(s.getFullYear(),s.getMonth(),s.getDate()+b.gun-1), n=Gun.diff(t,s);
  document.getElementById('n').innerHTML=(n>0?Gun.fmt(n)+'<small>'+(n===1?'day':'days')+'</small>':'Eid<small>is today</small>');
  document.getElementById('s').textContent=b.ad+' starts on '+Gun.date(s)+' and lasts '+b.gun+' days in Türkiye. '+b.ek;
  clearInterval(timer); timer=Gun.tick(document.getElementById('u'),function(){return s});
  document.getElementById('l').innerHTML=
   '<li><span>Eve (half day off in Türkiye)</span><b>'+Gun.date(Gun.parse(b.arefe))+'</b></li>'+
   '<li><span>Last day</span><b>'+Gun.date(son)+'</b></li>'+
   '<li><span>Days until the eve</span><b>'+Math.max(0,Gun.diff(t,Gun.parse(b.arefe)))+'</b></li>';
}
if(!gelecek.length){document.getElementById('s').textContent='Next year’s dates will be added soon.';}
gelecek.forEach(function(b,i){var x=document.createElement('button');x.type='button';x.className='pill';x.textContent=b.ad;x.dataset.ad=b.ad;x.onclick=function(){show(b)};tabs.appendChild(x);});
if(gelecek.length) show(gelecek[0]);""",
       body="""
<h2>Eid dates in 2027</h2>
<ul class="list">
  <li><span>Eve of Eid al-Fitr</span><b>Monday, March 8, 2027</b></li>
  <li><span>Eid al-Fitr</span><b>March 9–11, 2027</b></li>
  <li><span>Eve of Eid al-Adha</span><b>Saturday, May 15, 2027</b></li>
  <li><span>Eid al-Adha</span><b>May 16–19, 2027</b></li>
</ul>
<p class="sub">Source: the religious days calendar of Türkiye’s Presidency of Religious Affairs (Diyanet). Some countries start Eid a day earlier or later depending on moon sighting.</p>
<h2>Why does Eid move every year?</h2>
<p>The Islamic calendar follows the moon, so its year is about 11 days shorter than the solar year. That’s why both Eids come roughly 11 days earlier each year.</p>
"""),

  dict(slug="days-until-my-birthday", tr="dogum-gunume-kac-gun-var",
       title="How many days until my birthday? How many days old am I?",
       short="Days until my birthday",
       short_d="And how many days you have lived",
       desc="Enter your date of birth to see how many days are left until your next birthday, how many days you have lived and the date of your 10,000th day.",
       h1="How many days until my birthday?",
       lead="Pick your date of birth. You’ll see the days left until your next birthday, how many days you’ve lived and your round-number days.",
       ct="site-birthday",
       tool="""
<div class="tool">
  <div class="fields"><div><label for="d">Date of birth</label><input type="date" id="d" value="2000-01-01"></div></div>
  <div class="result" aria-live="polite">
    <div class="big" id="n">0<small>days</small></div>
    <p class="sub" id="s"></p>
    <ul class="list" id="l"></ul>
  </div>
</div>
<p class="sub" style="font-size:14px;margin-top:10px">The date is worked out only in your browser; it is never sent anywhere.</p>""",
       script="""
var D=document.getElementById('d'); D.max=Gun.iso(Gun.today());
function ord(n){var s=['th','st','nd','rd'],v=n%100;return n+(s[(v-20)%10]||s[v]||s[0])}
function run(){
  var b=Gun.parse(D.value), t=Gun.today(); if(!b||b>t) return;
  // Born on February 29: celebrated on February 28 in non-leap years
  function bday(y){var x=new Date(y,b.getMonth(),b.getDate()); if(x.getMonth()!==b.getMonth()) x=new Date(y,1,28); return x;}
  var nx=bday(t.getFullYear()); if(nx<t) nx=bday(t.getFullYear()+1);
  var n=Gun.diff(t,nx), yas=nx.getFullYear()-b.getFullYear(), lived=Gun.diff(b,t);
  document.getElementById('n').innerHTML=(n===0?'Today<small>happy birthday</small>':Gun.fmt(n)+'<small>'+(n===1?'day':'days')+'</small>');
  document.getElementById('s').textContent=(n===0?'You turn '+yas+' today.':'Your '+ord(yas)+' birthday is on '+Gun.date(nx)+'.');
  var r=[10000,15000,20000,25000,30000].filter(function(k){return k>lived})[0];
  var rd=new Date(b.getFullYear(),b.getMonth(),b.getDate()+r);
  document.getElementById('l').innerHTML=
   '<li><span>Days lived so far</span><b>'+Gun.fmt(lived)+' days</b></li>'+
   '<li><span>In weeks</span><b>'+Gun.fmt(Math.floor(lived/7))+' weeks</b></li>'+
   (r?'<li><span>Your '+Gun.fmt(r)+'th day</span><b>'+Gun.date(rd)+'</b></li>':'');
}
D.addEventListener('input',run); run();""",
       body="""
<h2>How is your age in days worked out?</h2>
<p>The calendar days from the day you were born until today are counted, including every February 29 in leap years. Your 10,000th day comes at about 27 years and 4 months, and many people celebrate it.</p>
<h2>Born on February 29?</h2>
<p>In years without a February 29, your birthday is taken as February 28. The day count is still exact.</p>
"""),
]

INDEX_EN = dict(slug="index", title="Free day counter tools", h1="Day counter tools",
                desc="How many days left, how many days since? Days between dates, New Year, Eid and birthday counters. Free, no sign-up.",
                lead="How many days left, how many days since? Count here, then track it on your iPhone with DaysGo if you like.",
                ct="site-tools", tr="index")

UI_EN = dict(home="Home", all="All tools", tools="Tools", other="Other tools",
             cta_h="Count your big days on your iPhone",
             cta_p="DaysGo counts the days left and the days since, down to the second. Free to download: one event is free; widgets, the Lock Screen countdown and reminders come with Pro.",
             cta_btn="Download on the App Store", app_aria="DaysGo app", icon_alt="DaysGo icon",
             f_home="Habitom and DaysGo", f_priv="DaysGo privacy", f_terms="Terms of use", f_support="Support",
             f_note="Calculations run in your browser; the dates you enter are never sent anywhere. This page has no ads, analytics or tracking tools.",
             f_copy="© 2026 Beyusoft · Server Doğan. Apple and App Store are trademarks of Apple Inc.")
