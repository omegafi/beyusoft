#!/usr/bin/env python3
"""Ücretsiz gün araçları sayfalarını (araclar/*.html) üretir.

Kullanım:
  python3 tools/build_araclar.py                         # sayfalar, alan adı olmadan
  python3 tools/build_araclar.py --domain https://ornek.com
      # + canonical etiketleri, sitemap.xml ve robots.txt

Sayfa gövdeleri PAGES içinde; ortak üst bilgi, DaysGo çağrısı ve alt bilgi tek yerde.
"""
import argparse, html, json, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "araclar"
APP_ID = "6742336109"

APPLE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.37 12.6c-.02-2.2 1.8-3.26 1.88-3.31-1.02-1.5-2.62-1.7-3.19-1.72-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.19-1.54 2.67-.39 6.63 1.11 8.8.73 1.06 1.6 2.25 2.75 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.88.69 1.19-.02 1.94-1.08 2.67-2.14.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.31-.89-2.33-3.57zM14.18 6.13c.61-.74 1.02-1.76.91-2.78-.88.04-1.94.59-2.57 1.32-.56.65-1.06 1.69-.93 2.69.98.08 1.98-.5 2.59-1.23z"/></svg>'

PAGES = [
  dict(slug="iki-tarih-arasi-kac-gun",
       title="İki tarih arası kaç gün? Gün hesaplama aracı",
       short="İki tarih arası kaç gün",
       short_d="Gün, hafta, ay ve iş günü",
       desc="İki tarih arasında kaç gün, hafta, ay ve hafta içi gün olduğunu anında hesapla. Ücretsiz, kayıt yok.",
       h1="İki tarih arası kaç gün?",
       lead="Başlangıç ve bitiş tarihini seç; aradaki günü, haftayı, ayı ve hafta içi günü hemen gör.",
       ct="site-iki-tarih",
       tool="""
<div class="tool">
  <div class="fields">
    <div><label for="a">Başlangıç tarihi</label><input type="date" id="a"></div>
    <div><label for="b">Bitiş tarihi</label><input type="date" id="b"></div>
  </div>
  <label class="check"><input type="checkbox" id="inc"> Bitiş gününü de say</label>
  <div class="result" aria-live="polite">
    <div class="big" id="n">0<small>gün</small></div>
    <p class="sub" id="s"></p>
    <ul class="list" id="l"></ul>
  </div>
</div>""",
       script="""
var A=document.getElementById('a'),B=document.getElementById('b'),I=document.getElementById('inc');
var t=Gun.today(); A.value=Gun.iso(t); B.value=Gun.iso(new Date(t.getFullYear()+1,0,1));
function run(){
  var a=Gun.parse(A.value),b=Gun.parse(B.value); if(!a||!b) return;
  var back=b<a; if(back){var x=a;a=b;b=x;}
  var n=Gun.diff(a,b)+(I.checked?1:0), md=Gun.monthsDays(a,b), wd=Gun.weekdays(a,new Date(b.getFullYear(),b.getMonth(),b.getDate()+(I.checked?1:0)));
  document.getElementById('n').innerHTML=Gun.fmt(n)+'<small>gün</small>';
  document.getElementById('s').textContent=Gun.date(a)+' ile '+Gun.date(b)+' arası'+(back?' (tarihler ters girildi, sıralandı)':'')+'.';
  var ym=[md.y?md.y+' yıl':'',md.m?md.m+' ay':'',md.d+' gün'].filter(Boolean).join(' ');
  document.getElementById('l').innerHTML=
    '<li><span>Hafta</span><b>'+Gun.fmt(Math.floor(n/7))+' hafta '+(n%7)+' gün</b></li>'+
    '<li><span>Ay ve gün</span><b>'+ym+'</b></li>'+
    '<li><span>Hafta içi gün (Pzt–Cum)</span><b>'+Gun.fmt(wd)+'</b></li>'+
    '<li><span>Saat</span><b>'+Gun.fmt(n*24)+'</b></li>';
}
[A,B,I].forEach(function(e){e.addEventListener('input',run)}); run();""",
       body="""
<h2>Nasıl hesaplanır?</h2>
<p>Araç iki tarihin takvim günlerini sayar: 1 Ocak ile 2 Ocak arası 1 gündür. Saat ve yaz saati değişimi sonuca girmez. Bir etkinliğin hem ilk hem son gününü saymak istiyorsan (ör. 3 günlük bir tatil) <b>Bitiş gününü de say</b> kutusunu işaretle; sonuca 1 gün eklenir.</p>
<h2>Hafta içi gün neden önemli?</h2>
<p>Teslim tarihi, izin ya da kargo süresi gibi işlerde çoğu zaman yalnızca pazartesi–cuma sayılır. Araç cumartesi ve pazarı düşer. Resmî tatilleri ayrıca düşmez; bayram ve tatil günlerini kendin çıkarmalısın.</p>
<h2>Ay hesabı</h2>
<p>“Ay ve gün” satırı takvim aylarını sayar: 15 Ocak’tan 15 Mart’a 2 ay olur, aradaki gün sayısı ayların uzunluğuna göre değişir. Gün sayısı ise her zaman kesindir.</p>
"""),

  dict(slug="yilbasina-kac-gun-kaldi",
       title="Yılbaşına kaç gün kaldı? Canlı geri sayım",
       short="Yılbaşına kaç gün kaldı",
       short_d="Saniye saniye canlı sayaç",
       desc="Yeni yıla kaç gün, saat, dakika ve saniye kaldığını canlı gör. Yılın yüzde kaçının geçtiğini de hesaplar.",
       h1="Yılbaşına kaç gün kaldı?",
       lead="Yeni yıla kalan süre, cihazının saatine göre saniye saniye.",
       ct="site-yilbasi",
       tool="""
<div class="tool">
  <div class="result" style="margin:0;padding:0;border:0" aria-live="off">
    <div class="big" id="n">0<small>gün</small></div>
    <p class="sub" id="s"></p>
    <div class="units" id="u"></div>
    <ul class="list" id="l"></ul>
  </div>
</div>""",
       script="""
var t=Gun.today(), ny=new Date(t.getFullYear()+1,0,1), y0=new Date(t.getFullYear(),0,1);
var n=Gun.diff(t,ny), total=Gun.diff(y0,ny), past=Gun.diff(y0,t);
document.getElementById('n').innerHTML=Gun.fmt(n)+'<small>gün</small>';
document.getElementById('s').textContent=ny.getFullYear()+' yılının ilk günü '+Gun.date(ny)+'.';
Gun.tick(document.getElementById('u'),function(){return ny});
document.getElementById('l').innerHTML=
  '<li><span>'+t.getFullYear()+' yılından geçen</span><b>'+past+' / '+total+' gün (%'+(past/total*100).toLocaleString('tr-TR',{maximumFractionDigits:1})+')</b></li>'+
  '<li><span>Kalan hafta</span><b>'+Math.floor(n/7)+' hafta '+(n%7)+' gün</b></li>'+
  '<li><span>Kalan hafta sonu (cumartesi)</span><b>'+(function(){var c=0,d=new Date(t);for(var i=0;i<n;i++){if(d.getDay()===6)c++;d.setDate(d.getDate()+1)}return c})()+'</b></li>';""",
       body="""
<h2>Gün sayısı nasıl bulunur?</h2>
<p>Bugünden 1 Ocak’a kadar olan takvim günleri sayılır. Bugün sayıya girmez, yılbaşı gecesi sayaç “1 gün”den sıfıra döner. Saat, dakika ve saniye kutuları gece yarısına kalan tam süreyi gösterir.</p>
<h2>Yılın yüzde kaçı geçti?</h2>
<p>Yıl 365 gün, artık yıllarda (2028 gibi) 366 gündür. Geçen gün sayısı yılın toplam gününe bölünür; yıl hedeflerine ne kadar zaman kaldığını görmek için iyi bir ölçü.</p>
"""),

  dict(slug="bayrama-kac-gun-kaldi",
       title="Bayrama kaç gün kaldı? Ramazan ve Kurban Bayramı 2027",
       short="Bayrama kaç gün kaldı",
       short_d="Ramazan ve Kurban Bayramı",
       desc="Ramazan Bayramı ve Kurban Bayramı 2027’ye kaç gün kaldığını canlı gör. Arefe ve bayram günleri Diyanet takvimine göre.",
       h1="Bayrama kaç gün kaldı?",
       lead="Ramazan Bayramı ve Kurban Bayramı’na kalan süre. Tarihler Diyanet’in 2027 dini günler takvimine göredir.",
       ct="site-bayram",
       tool="""
<div class="tool">
  <div class="row" role="group" aria-label="Bayram seç" id="tabs"></div>
  <div class="result" style="margin:0;padding:0;border:0">
    <div class="big" id="n">0<small>gün</small></div>
    <p class="sub" id="s"></p>
    <div class="units" id="u"></div>
    <ul class="list" id="l"></ul>
  </div>
</div>""",
       script="""
// Diyanet 2027 takvimi: Ramazan Bayramı 9–11 Mart (arefe 8 Mart), Kurban Bayramı 16–19 Mayıs (arefe 15 Mayıs).
// Sonraki yılların tarihleri Diyanet açıklayınca eklenmeli.
var B=[
 {ad:'Ramazan Bayramı',bas:'2027-03-09',gun:3,arefe:'2027-03-08',ek:'İlk oruç 8 Şubat 2027.'},
 {ad:'Kurban Bayramı',bas:'2027-05-16',gun:4,arefe:'2027-05-15',ek:''}
];
var t=Gun.today(), timer, tabs=document.getElementById('tabs');
var gelecek=B.filter(function(b){var s=Gun.parse(b.bas);return Gun.diff(t,new Date(s.getFullYear(),s.getMonth(),s.getDate()+b.gun))>0});
function show(b){
  [].forEach.call(tabs.children,function(x){x.setAttribute('aria-pressed',x.dataset.ad===b.ad)});
  var s=Gun.parse(b.bas), son=new Date(s.getFullYear(),s.getMonth(),s.getDate()+b.gun-1), n=Gun.diff(t,s);
  document.getElementById('n').innerHTML=(n>0?Gun.fmt(n)+'<small>gün</small>':'Bayram<small>bugün</small>');
  document.getElementById('s').textContent=b.ad+' '+Gun.date(s)+' günü başlar, '+b.gun+' gün sürer. '+b.ek;
  clearInterval(timer); timer=Gun.tick(document.getElementById('u'),function(){return s});
  document.getElementById('l').innerHTML=
   '<li><span>Arefe (yarım gün)</span><b>'+Gun.date(Gun.parse(b.arefe))+'</b></li>'+
   '<li><span>Bayramın son günü</span><b>'+Gun.date(son)+'</b></li>'+
   '<li><span>Arefeye kalan</span><b>'+Math.max(0,Gun.diff(t,Gun.parse(b.arefe)))+' gün</b></li>';
}
if(!gelecek.length){document.getElementById('s').textContent='Yeni yılın bayram tarihleri yakında eklenecek.';}
gelecek.forEach(function(b,i){var x=document.createElement('button');x.type='button';x.className='pill';x.textContent=b.ad;x.dataset.ad=b.ad;x.onclick=function(){show(b)};tabs.appendChild(x);});
if(gelecek.length) show(gelecek[0]);""",
       body="""
<h2>2027 bayram tarihleri</h2>
<ul class="list">
  <li><span>Ramazan Bayramı arefesi</span><b>8 Mart 2027 Pazartesi</b></li>
  <li><span>Ramazan Bayramı</span><b>9–11 Mart 2027</b></li>
  <li><span>Kurban Bayramı arefesi</span><b>15 Mayıs 2027 Cumartesi</b></li>
  <li><span>Kurban Bayramı</span><b>16–19 Mayıs 2027</b></li>
</ul>
<p class="sub">Kaynak: Diyanet İşleri Başkanlığı dini günler takvimi. Hicri takvim aya bağlı olduğu için bayramlar her yıl yaklaşık 11 gün öne gelir.</p>
<h2>Bayram tatili kaç gün?</h2>
<p>Arefe günü öğleden sonra yarım gün resmî tatildir. Ramazan Bayramı 3, Kurban Bayramı 4 gündür. Hükümet bazı yıllarda araya kalan günleri idari izin ilan ederek tatili uzatır; bu karar ayrıca açıklanır.</p>
"""),

  dict(slug="dogum-gunume-kac-gun-var",
       title="Doğum günüme kaç gün var? Kaç günlük oldum?",
       short="Doğum günüme kaç gün var",
       short_d="Ve bugüne kadar kaç gün yaşadın",
       desc="Doğum tarihini gir: sonraki doğum gününe kaç gün kaldığını, kaç gündür yaşadığını ve 10.000. gününün tarihini gör.",
       h1="Doğum günüme kaç gün var?",
       lead="Doğum tarihini seç. Sonraki doğum gününe kalan günü, bugüne kadar kaç gün yaşadığını ve yuvarlak günlerini görürsün.",
       ct="site-dogum-gunu",
       tool="""
<div class="tool">
  <div class="fields"><div><label for="d">Doğum tarihi</label><input type="date" id="d" value="2000-01-01"></div></div>
  <div class="result" aria-live="polite">
    <div class="big" id="n">0<small>gün</small></div>
    <p class="sub" id="s"></p>
    <ul class="list" id="l"></ul>
  </div>
</div>
<p class="sub" style="font-size:14px;margin-top:10px">Tarih yalnızca tarayıcında hesaplanır; hiçbir yere gönderilmez.</p>""",
       script="""
var D=document.getElementById('d'); D.max=Gun.iso(Gun.today());
function run(){
  var b=Gun.parse(D.value), t=Gun.today(); if(!b||b>t) return;
  // 29 Şubat doğanlar artık olmayan yılda 28 Şubat'ta kutlar
  function bday(y){var x=new Date(y,b.getMonth(),b.getDate()); if(x.getMonth()!==b.getMonth()) x=new Date(y,1,28); return x;}
  var nx=bday(t.getFullYear()); if(nx<t) nx=bday(t.getFullYear()+1);
  var n=Gun.diff(t,nx), yas=nx.getFullYear()-b.getFullYear(), lived=Gun.diff(b,t);
  document.getElementById('n').innerHTML=(n===0?'Bugün<small>iyi ki doğdun</small>':Gun.fmt(n)+'<small>gün</small>');
  document.getElementById('s').textContent=(n===0?yas+' yaşına girdin.':yas+'. doğum günün '+Gun.date(nx)+'.');
  var r=[10000,15000,20000,25000,30000].filter(function(k){return k>lived})[0];
  var rd=new Date(b.getFullYear(),b.getMonth(),b.getDate()+r);
  document.getElementById('l').innerHTML=
   '<li><span>Bugüne kadar yaşadığın</span><b>'+Gun.fmt(lived)+' gün</b></li>'+
   '<li><span>Hafta olarak</span><b>'+Gun.fmt(Math.floor(lived/7))+' hafta</b></li>'+
   (r?'<li><span>'+Gun.fmt(r)+'. günün</span><b>'+Gun.date(rd)+'</b></li>':'');
}
D.addEventListener('input',run); run();""",
       body="""
<h2>Kaç günlük olduğun nasıl hesaplanır?</h2>
<p>Doğduğun günden bugüne kadarki takvim günleri sayılır; artık yıllardaki 29 Şubat’lar da dahildir. 10.000. gün yaklaşık 27 yaş 4 ayda gelir; birçok kişi bu günü ayrıca kutlar.</p>
<h2>29 Şubat’ta doğduysan</h2>
<p>Artık olmayan yıllarda doğum günün 28 Şubat kabul edilir. Gün sayısı yine kesindir.</p>
"""),
]

INDEX = dict(slug="index", title="Ücretsiz gün hesaplama araçları", h1="Gün hesaplama araçları",
             desc="Kaç gün kaldı, kaç gün geçti? İki tarih arası, yılbaşı, bayram ve doğum günü hesaplayıcıları. Ücretsiz, kayıt yok.",
             lead="Kaç gün kaldı, kaç gün geçti? Hesapla, sonra istersen DaysGo ile iPhone’unda takip et.", ct="site-araclar")


def store(ct):
    return f"https://apps.apple.com/tr/app/id{APP_ID}?ct={ct}"


def page(p, domain):
    canon = f'<link rel="canonical" href="{domain}/araclar/{"" if p["slug"]=="index" else p["slug"]+".html"}">' if domain else ""
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": p["title"], "description": p["desc"],
          "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "tr",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY"}}
    if domain: ld["url"] = f"{domain}/araclar/{p['slug']}.html"
    others = [q for q in PAGES if q["slug"] != p["slug"]]
    more = "".join(f'<a href="{q["slug"]}.html">{q["short"]}<span>{q["short_d"]}</span></a>' for q in others)
    tool = p.get("tool", "")
    script = f'<script src="arac.js"></script>\n<script>\n{p["script"]}\n</script>' if p.get("script") else ""
    body = p.get("body", "")
    e = html.escape
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
{canon}
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["desc"])}">
<meta property="og:locale" content="tr_TR">
<meta property="og:image" content="{(domain or "..")}/assets/shots/daysgo-detay.jpg">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="../assets/daysgo-icon.png">
<link rel="stylesheet" href="arac.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div class="wrap">
<header class="top">
  <a class="brand" href="../index.html"><img src="../assets/daysgo-icon.png" alt="">DaysGo</a>
  <a href="{'../index.html' if p['slug']=='index' else 'index.html'}">{'Ana sayfa' if p['slug']=='index' else 'Tüm araçlar'}</a>
</header>
<main>
<h1>{e(p["h1"])}</h1>
<p class="lead">{e(p["lead"])}</p>
{tool}
<aside class="cta" aria-label="DaysGo uygulaması">
  <img src="../assets/daysgo-icon.png" alt="DaysGo simgesi" width="64" height="64">
  <div>
    <h3>Önemli günlerini iPhone’unda say</h3>
    <p>DaysGo kalan ve geçen günü saniyesine kadar sayar; bayram tarihleri kendiliğinden gelir. Ücretsiz indir: bir etkinlik ücretsiz; widget, kilit ekranı sayacı ve hatırlatıcılar Pro ile.</p>
  </div>
  <a class="btn" href="{store(p['ct'])}">{APPLE_SVG}App Store’dan indir</a>
</aside>
{body}
<h2>{'Araçlar' if p['slug']=='index' else 'Diğer araçlar'}</h2>
<div class="more">{more}</div>
</main>
<footer class="foot">
  <nav><a href="../index.html">Habitom ve DaysGo</a><a href="../legal/daysgo-privacy.html">DaysGo gizlilik</a><a href="../legal/daysgo-terms.html">Kullanım koşulları</a><a href="../legal/support.html">Destek</a></nav>
  <p>Hesaplamalar tarayıcında yapılır; girdiğin tarih hiçbir yere gönderilmez. Bu sayfada reklam, analiz ve izleme aracı yoktur.</p>
  <p>© 2026 Beyusoft · Server Doğan. Apple ve App Store, Apple Inc.’in ticari markalarıdır.</p>
</footer>
</div>
{script}
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", help="https://ornek.com (sonunda / olmadan)")
    a = ap.parse_args()
    dom = (a.domain or "").rstrip("/")
    OUT.mkdir(exist_ok=True)
    idx = dict(INDEX, body="")
    for p in PAGES + [idx]:
        (OUT / f"{p['slug']}.html").write_text(page(p, dom), encoding="utf-8")
    # İndeks sayfasında "Diğer araçlar" yerine tüm araçlar listelenir (page() index slug'ını dışlamaz, hepsi görünür)
    if dom:
        today = datetime.date.today().isoformat()
        urls = [f"{dom}/", f"{dom}/habitom/", f"{dom}/daysgo/", f"{dom}/tartio/", f"{dom}/araclar/"] + [f"{dom}/araclar/{p['slug']}.html" for p in PAGES]
        (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
        (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {dom}/sitemap.xml\n", encoding="utf-8")
    print("yazıldı:", ", ".join(p["slug"] for p in PAGES + [idx]), "| sitemap:", "evet" if dom else "hayır (--domain yok)")


if __name__ == "__main__":
    main()
