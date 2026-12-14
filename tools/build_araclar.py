#!/usr/bin/env python3
"""Ücretsiz gün araçları sayfalarını üretir: Türkçe araclar/*.html, İngilizce calculators/*.html.
İngilizce metinler tools/araclar_en.py içinde; her İngilizce aracın Türkçe karşılığı "tr" alanında.

Kullanım:
  python3 tools/build_araclar.py                         # sayfalar, alan adı olmadan
  python3 tools/build_araclar.py --domain https://ornek.com
      # + canonical etiketleri, sitemap.xml ve robots.txt

Sayfa gövdeleri PAGES içinde; ortak üst bilgi, DaysGo çağrısı ve alt bilgi tek yerde.
"""
import argparse, html, json, pathlib, datetime
from dil import DOMAIN, redirect_script, alternates, switch_link
from araclar_en import PAGES_EN, INDEX_EN, UI_EN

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

UI_TR = dict(home="Ana sayfa", all="Tüm araçlar", tools="Araçlar", other="Diğer araçlar",
             cta_h="Önemli günlerini iPhone’unda say",
             cta_p="DaysGo kalan ve geçen günü saniyesine kadar sayar. Ücretsiz indir: bir etkinlik ücretsiz; widget, kilit ekranı sayacı ve hatırlatıcılar Pro ile.",
             cta_btn="App Store’dan indir", app_aria="DaysGo uygulaması", icon_alt="DaysGo simgesi",
             f_home="Habitom ve DaysGo", f_priv="DaysGo gizlilik", f_terms="Kullanım koşulları", f_support="Destek",
             f_note="Hesaplamalar tarayıcında yapılır; girdiğin tarih hiçbir yere gönderilmez. Bu sayfada reklam, analiz ve izleme aracı yoktur.",
             f_copy="© 2026 Beyusoft · Server Doğan. Apple ve App Store, Apple Inc.’in ticari markalarıdır.")

LANGS = {
    "tr": dict(dir="araclar", pages=PAGES, index=INDEX, ui=UI_TR, home="../tr/", locale="tr_TR", cur="TRY", store="tr/"),
    "en": dict(dir="calculators", pages=PAGES_EN, index=INDEX_EN, ui=UI_EN, home="../", locale="en_US", cur="USD", store=""),
}
# Türkçe slug -> İngilizce slug
TR2EN = {p["tr"]: p["slug"] for p in PAGES_EN + [INDEX_EN]}


def fname(slug):
    return "" if slug == "index" else slug + ".html"


def urls(slug, lang):
    """(en_url, tr_url) bu aracın iki dildeki adresi."""
    tr_slug = slug if lang == "tr" else next(p["tr"] for p in PAGES_EN + [INDEX_EN] if p["slug"] == slug)
    en_slug = TR2EN[tr_slug]
    return f"{DOMAIN}/calculators/{fname(en_slug)}", f"{DOMAIN}/araclar/{fname(tr_slug)}"


def page(p, lang):
    L = LANGS[lang]; u = L["ui"]; e = html.escape
    en_url, tr_url = urls(p["slug"], lang)
    url = en_url if lang == "en" else tr_url
    other = tr_url if lang == "en" else en_url
    other_rel = other.replace(DOMAIN + "/", "../") or "../"
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": p["title"], "description": p["desc"],
          "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": lang, "url": url,
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": L["cur"]}}
    others = [q for q in L["pages"] if q["slug"] != p["slug"]]
    more = "".join(f'<a href="{q["slug"]}.html">{e(q["short"])}<span>{e(q["short_d"])}</span></a>' for q in others)
    script = f'<script src="../araclar/arac.js"></script>\n<script>\n{p["script"]}\n</script>' if p.get("script") else ""
    store = f"https://apps.apple.com/{L['store']}app/id{APP_ID}?ct={p['ct']}"
    is_index = p["slug"] == "index"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<link rel="canonical" href="{url}">
{alternates(en_url, tr_url)}
{redirect_script(lang, other_rel)}<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["desc"])}">
<meta property="og:locale" content="{L["locale"]}">
<meta property="og:image" content="{DOMAIN}/assets/shots/daysgo-detay.jpg">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="../assets/daysgo-icon.png">
<link rel="stylesheet" href="../araclar/arac.css">
<style>.top .lang{{margin-left:auto}}.top .lang+a{{margin-left:14px}}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div class="wrap">
<header class="top">
  <a class="brand" href="{L["home"]}"><img src="../assets/daysgo-icon.png" alt="">DaysGo</a>
  {switch_link(lang, other_rel)}
  <a href="{L["home"] if is_index else "./"}">{u["home"] if is_index else u["all"]}</a>
</header>
<main>
<h1>{e(p["h1"])}</h1>
<p class="lead">{e(p["lead"])}</p>
{p.get("tool", "")}
<aside class="cta" aria-label="{u["app_aria"]}">
  <img src="../assets/daysgo-icon.png" alt="{u["icon_alt"]}" width="64" height="64">
  <div>
    <h3>{u["cta_h"]}</h3>
    <p>{u["cta_p"]}</p>
  </div>
  <a class="btn" href="{store}">{APPLE_SVG}{u["cta_btn"]}</a>
</aside>
{p.get("body", "")}
<h2>{u["tools"] if is_index else u["other"]}</h2>
<div class="more">{more}</div>
</main>
<footer class="foot">
  <nav><a href="{L["home"]}">{u["f_home"]}</a><a href="../legal/daysgo-privacy.html">{u["f_priv"]}</a><a href="../legal/daysgo-terms.html">{u["f_terms"]}</a><a href="../legal/support.html">{u["f_support"]}</a></nav>
  <p>{u["f_note"]}</p>
  <p>{u["f_copy"]}</p>
</footer>
</div>
{script}
</body>
</html>
"""


def sitemap():
    """Her sayfa iki dildeki karşılığıyla (hreflang) listelenir."""
    pairs = [(f"{DOMAIN}/", f"{DOMAIN}/tr/"), (f"{DOMAIN}/habitom/", f"{DOMAIN}/tr/habitom/"),
             (f"{DOMAIN}/daysgo/", f"{DOMAIN}/tr/daysgo/")]
    pairs += [urls(p["slug"], "en") for p in [INDEX_EN] + PAGES_EN]
    today = datetime.date.today().isoformat()
    out = []
    for en, tr in pairs:
        alt = (f'<xhtml:link rel="alternate" hreflang="en" href="{en}"/><xhtml:link rel="alternate" hreflang="tr" href="{tr}"/>'
               f'<xhtml:link rel="alternate" hreflang="x-default" href="{en}"/>')
        for u in (en, tr):
            out.append(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod>{alt}</url>\n")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                                      + "".join(out) + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
    return len(out)


def main():
    done = []
    for lang, L in LANGS.items():
        out = ROOT / L["dir"]
        out.mkdir(exist_ok=True)
        for p in L["pages"] + [dict(L["index"], body="")]:
            (out / f"{p['slug']}.html").write_text(page(p, lang), encoding="utf-8")
            done.append(f"{L['dir']}/{p['slug']}.html")
    print("yazıldı:", ", ".join(done), "| sitemap:", sitemap(), "adres")


if __name__ == "__main__":
    main()
