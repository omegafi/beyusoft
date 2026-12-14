// Ücretsiz gün araçları için ortak yardımcılar. DaysGo ile aynı sayım:
// iki tarihin gün başları arasındaki takvim günü (saat ve yaz saati farkı sayıma girmez).
(function(){try{var t=localStorage.getItem('tema');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;}catch(e){}})();

// Sayfa dili: Türkçe sayfada tr-TR, İngilizcede en-US biçimi
var GUN_EN = document.documentElement.lang === 'en', GUN_LOC = GUN_EN ? 'en-US' : 'tr-TR';

var Gun = {
  // "2027-03-09" → yerel gece yarısı Date
  parse: function(s){ if(!s) return null; var p=s.split('-').map(Number); return new Date(p[0],p[1]-1,p[2]); },
  iso: function(d){ return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); },
  today: function(){ var n=new Date(); return new Date(n.getFullYear(),n.getMonth(),n.getDate()); },
  // Takvim günü farkı (b - a); UTC ile hesaplanır, yaz saati kaymasından etkilenmez
  diff: function(a,b){ return Math.round((Date.UTC(b.getFullYear(),b.getMonth(),b.getDate())-Date.UTC(a.getFullYear(),a.getMonth(),a.getDate()))/864e5); },
  fmt: function(n){ return n.toLocaleString(GUN_LOC); },
  date: function(d){ return d.toLocaleDateString(GUN_LOC,{day:'numeric',month:'long',year:'numeric',weekday:'long'}); },
  // Tam ay + kalan gün (a < b)
  monthsDays: function(a,b){
    var m=(b.getFullYear()-a.getFullYear())*12+(b.getMonth()-a.getMonth());
    // Ayın son gününü aşma: 31 Ocak + 1 ay = 28/29 Şubat
    function add(k){ var last=new Date(a.getFullYear(),a.getMonth()+k+1,0).getDate(); return new Date(a.getFullYear(),a.getMonth()+k,Math.min(a.getDate(),last)); }
    var x=add(m);
    while(m>0 && x>b){ m--; x=add(m); }
    return {y:Math.floor(m/12), m:m%12, d:Gun.diff(x,b)};
  },
  // Hafta içi günleri (başlangıç dahil, bitiş hariç)
  weekdays: function(a,b){
    var n=Gun.diff(a,b), full=Math.floor(n/7), c=full*5, d=new Date(a.getFullYear(),a.getMonth(),a.getDate()+full*7);
    for(var i=0;i<n%7;i++){ var w=d.getDay(); if(w!==0&&w!==6) c++; d.setDate(d.getDate()+1); }
    return c;
  },
  // Hedef ana kadar gün/saat/dakika/saniye
  parts: function(target){
    var ms=Math.max(0,target-new Date()), s=Math.floor(ms/1000);
    return {d:Math.floor(s/86400), h:Math.floor(s%86400/3600), m:Math.floor(s%3600/60), s:s%60};
  },
  // Kutuları her saniye günceller
  tick: function(el, getTarget){
    function draw(){
      var p=Gun.parts(getTarget());
      el.innerHTML=['d','h','m','s'].map(function(k,i){
        return '<div><b>'+(k==='d'?Gun.fmt(p[k]):String(p[k]).padStart(2,'0'))+'</b><span>'+(GUN_EN?['days','hours','minutes','seconds']:['gün','saat','dakika','saniye'])[i]+'</span></div>';
      }).join('');
    }
    draw(); return setInterval(draw,1000);
  }
};
