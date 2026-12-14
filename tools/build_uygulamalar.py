#!/usr/bin/env python3
"""Her uygulama için arama motorunun okuyabileceği ayrı sayfa üretir: habitom/, daysgo/, tartio/.

Veri tek yerde: ana sayfadaki (index.html) ICONS ve APPS nesneleri. Ana sayfada bir metin
değişince bu betiği yeniden çalıştır:
  python3 tools/build_uygulamalar.py --domain https://omegafi.github.io/beyusoft

Node.js gerekir (APPS nesnesi JavaScript olduğu için onunla okunur).
"""
import argparse, html, json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape

# Arama sonucu için başlık ve açıklama; sayfa metni APPS'ten gelir.
META = {
    "habitom": dict(
        name="Habitom", store_id="6761863172", color="#3AB24C", on="#fff",
        title="Habitom: alışkanlık takibi ve seri uygulaması (iPhone)",
        desc="Habitom ile alışkanlıklarını her gün tek dokunuşla işaretle: görev, sayaç ve zamanlayıcı, seri takvimi, widget ve 100’den fazla hazır alışkanlık. Ücretsiz başla.",
        category="HealthApplication",
        legal=("habitom-privacy", "habitom-terms"), mail="habitro2026@gmail.com"),
    "daysgo": dict(
        name="DaysGo", store_id="6742336109", color="var(--ink)", on="var(--bg)",
        title="DaysGo: geri sayım ve gün sayacı uygulaması (iPhone)",
        desc="DaysGo bayrama, doğum gününe, sınava kalan günü saniyesine kadar sayar; geçen günü de tutar. Widget, Dinamik Ada ve Apple Watch. Ücretsiz başla.",
        category="UtilitiesApplication",
        legal=("daysgo-privacy", "daysgo-terms"), mail="support@serverdogan.com"),
    "tartio": dict(
        name="Tartio", store_id="", color="#8a66c4", on="#fff",
        title="Tartio: kilo, öğün, su ve oruç takibi (yakında, iPhone)",
        desc="Tartio kilo, öğün, su ve aralıklı oruç kaydını tek günlükte toplar; trend çizgisi ve hedef tahmini gösterir. Henüz geliştiriliyor, yakında App Store’da.",
        category="HealthApplication",
        legal=("tartio-privacy", "tartio-terms"), mail=""),
}
APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.37 12.6c-.02-2.2 1.8-3.26 1.88-3.31-1.02-1.5-2.62-1.7-3.19-1.72-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.19-1.54 2.67-.39 6.63 1.11 8.8.73 1.06 1.6 2.25 2.75 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.88.69 1.19-.02 1.94-1.08 2.67-2.14.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.31-.89-2.33-3.57zM14.18 6.13c.61-.74 1.02-1.76.91-2.78-.88.04-1.94.59-2.57 1.32-.56.65-1.06 1.69-.93 2.69.98.08 1.98-.5 2.59-1.23z"/></svg>'

CSS = """
.app-top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:18px 0;flex-wrap:wrap}
.app-top .brand{font-family:var(--display);font-weight:800;font-size:22px;text-decoration:none}
.switch{display:flex;gap:6px;flex-wrap:wrap}
.switch a{display:flex;align-items:center;gap:6px;text-decoration:none;font-weight:600;font-size:15px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:6px 12px 6px 6px}
.switch a img{width:24px;height:24px;border-radius:6px}
.switch a[aria-current="page"]{color:var(--ink);border-color:var(--ink)}
.hero{display:grid;gap:28px;align-items:center;margin:18px 0 10px}
.hero .icon{width:84px;height:84px;border-radius:20px;display:block}
.hero .kicker{font-weight:700;color:var(--muted);margin:16px 0 0}
.hero h1{margin:6px 0 12px}
.hero .btn{background:var(--app);color:var(--on)!important;margin-top:4px}
.hero .plan{color:var(--muted);font-size:15px;margin-top:12px;max-width:52ch}
.hero .shot{justify-self:center}
.notice{margin:0 0 16px;padding:10px 14px;border-radius:14px;background:rgba(138,102,196,.14);font-size:15px;max-width:46ch}
.shot img,.feat img{display:block;width:100%;height:auto;border-radius:30px;border:6px solid #1c1e21;box-shadow:0 24px 60px -30px rgba(0,0,0,.6)}
.hero .shot{width:min(280px,72vw)}
.feat{display:grid;gap:22px;align-items:center;padding:34px 0;border-top:1px solid var(--line)}
.feat h2{margin:0 0 8px}
.feat .label{font-size:14px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:0 0 6px}
.feat .pics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;max-width:420px}
.feat .pics.one{grid-template-columns:minmax(0,210px)}
.feat figcaption{font-size:13px;color:var(--muted);margin-top:8px;line-height:1.35}
.all{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin-top:16px}
.all article{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px}
.all h3{display:flex;align-items:center;gap:8px;font-size:17px;margin:8px 0 4px}
.all svg{width:26px;height:26px;fill:none;stroke:var(--app-icon);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.all .short{font-weight:600;margin:0 0 6px}
.all p{font-size:15px;color:var(--muted);margin:0}
.tag{font-size:12px;font-weight:700;border-radius:999px;padding:2px 8px;background:var(--app);color:var(--on)}
.note{color:var(--muted);font-size:14px;margin-top:14px}
@media (min-width:760px){
  .hero{grid-template-columns:1.2fr .8fr}
  .feat{grid-template-columns:1fr 1fr}
  .feat:nth-of-type(even) .txt{order:2}
}
"""


def read_apps():
    js = r"""
const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');
const a=s.indexOf('var ICONS='), b=s.indexOf('var root=document.documentElement');
process.stdout.write(require('vm').runInNewContext(s.slice(a,b)+';JSON.stringify({ICONS,APPS})',{}));
"""
    out = subprocess.run(["node", "-e", js, str(ROOT / "index.html")], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def store(m, ct):
    return f"https://apps.apple.com/tr/app/id{m['store_id']}?ct={ct}" if m["store_id"] else ""


def page(key, a, icons, dom):
    m = META[key]
    url = f"{dom}/{key}/"
    pic = lambda s, lazy=True: (f'<img src="../assets/shots/{s[0]}.jpg" width="600" height="1304" alt="{e(s[1])}"'
                                + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '>')
    hero_shot = a["f"][0]["s"][0]
    cta = (f'<a class="btn" href="{store(m, "site-" + key)}">{APPLE}{e(a["cta"])}</a>' if m["store_id"]
           else f'<span class="btn" aria-disabled="true">{e(a["cta"])}</span>')
    notice = ('<p class="notice"><b>Henüz yayında değil.</b> Tartio şu an geliştiriliyor; App Store’da yok. '
              'Ekranlar geliştirme sürümünden, demo verisiyle.</p>') if key == "tartio" else ""
    feats = []
    for i, f in enumerate(a["f"]):
        # İlk özelliğin ilk ekranı zaten üstte büyük gösteriliyor; tekrarlama
        shots = (f["s"][1:3] if i == 0 and len(f["s"]) > 1 else f["s"][:2])
        figs = "".join(f"<figure style=\"margin:0\">{pic(s)}<figcaption>{e(s[1])}</figcaption></figure>" for s in shots)
        feats.append(f"""<section class="feat"><div class="txt"><p class="label">{e(f['c'])}</p><h2>{e(f['h'])}</h2><p>{e(f['d'])}</p></div>
<div class="pics{' one' if len(shots) == 1 else ''}">{figs}</div></section>""")
    cards = "".join(
        f"""<article><svg viewBox="0 0 24 24" aria-hidden="true">{icons.get(x[0], '')}</svg>
<h3>{e(x[1])}{' <span class="tag">' + e(x[3]) + '</span>' if x[3] else ''}</h3><p class="short">{e(x[2])}</p><p>{e(x[5])}</p></article>"""
        for x in a["all"])
    switch = "".join(
        f'<a href="../{k}/"{" aria-current=\"page\"" if k == key else ""}><img src="../assets/{k}-icon.png" alt="">{META[k]["name"]}</a>'
        for k in META)
    extra = ""
    if key == "daysgo":
        extra = """<h2>Ücretsiz gün hesaplama araçları</h2><p>Uygulamayı indirmeden hemen hesapla:</p>
<div class="more"><a href="../araclar/iki-tarih-arasi-kac-gun.html">İki tarih arası kaç gün<span>Gün, hafta, ay ve iş günü</span></a>
<a href="../araclar/yilbasina-kac-gun-kaldi.html">Yılbaşına kaç gün kaldı<span>Saniye saniye canlı sayaç</span></a>
<a href="../araclar/bayrama-kac-gun-kaldi.html">Bayrama kaç gün kaldı<span>Ramazan ve Kurban Bayramı</span></a>
<a href="../araclar/dogum-gunume-kac-gun-var.html">Doğum günüme kaç gün var<span>Ve bugüne kadar kaç gün yaşadın</span></a></div>"""
    ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": m["name"], "description": m["desc"],
          "operatingSystem": "iOS", "applicationCategory": m["category"], "inLanguage": "tr", "url": url,
          "image": f"{dom}/assets/{key}-icon.png", "author": {"@type": "Organization", "name": "Beyusoft"}}
    if m["store_id"]:
        ld["installUrl"] = f"https://apps.apple.com/tr/app/id{m['store_id']}"
        ld["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "TRY"}
    legal = "".join(f'<a href="../legal/{p}.html">{t}</a>' for p, t in zip(m["legal"], ("Gizlilik", "Kullanım koşulları")))
    itunes = f'<meta name="apple-itunes-app" content="app-id={m["store_id"]}">' if m["store_id"] else ""
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(m["title"])}</title>
<meta name="description" content="{e(m["desc"])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(m["title"])}">
<meta property="og:description" content="{e(m["desc"])}">
<meta property="og:image" content="{dom}/assets/shots/{hero_shot[0]}.jpg">
<meta property="og:locale" content="tr_TR">
<meta property="og:site_name" content="Beyusoft">
{itunes}
<meta name="color-scheme" content="light dark">
<link rel="icon" href="../assets/{key}-icon.png">
<link rel="apple-touch-icon" href="../assets/{key}-icon.png">
<link rel="stylesheet" href="../araclar/arac.css">
<style>:root{{--app:{m["color"]};--on:{m["on"]};--app-icon:{m["color"] if key != "daysgo" else "var(--ink)"}}}{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div class="wrap">
<header class="app-top">
  <a class="brand" href="../">Beyusoft</a>
  <nav class="switch" aria-label="Uygulamalar">{switch}</nav>
</header>
<main>
<section class="hero">
  <div>
    <img class="icon" src="../assets/{key}-icon.png" width="84" height="84" alt="{m['name']} simgesi">
    <p class="kicker">{m['name']} · iPhone uygulaması</p>
    <h1>{e(a["title"])}</h1>
    <p class="lead">{e(a["lede"])}</p>
    {notice}
    {cta}
    <p class="plan">{e(a["plan"])}</p>
  </div>
  <div class="shot">{pic(hero_shot, lazy=False)}</div>
</section>
{''.join(feats)}
<h2>{e(a["allTitle"])}</h2>
<p class="lead" style="margin-bottom:0">{e(a["allSub"])}</p>
<div class="all">{cards}</div>
<p class="note">{e(a["note"])}</p>
{extra}
</main>
<footer class="foot">
  <nav><a href="../">Beyusoft ana sayfa</a>{legal}<a href="../legal/support.html">Destek</a><a href="../araclar/">Gün hesaplama araçları</a>{f'<a href="mailto:{m["mail"]}">{m["mail"]}</a>' if m["mail"] else ''}</nav>
  <p><b>Hesap yok, takip yok.</b> Girdiğin her şey iPhone’unda kalır. Bu sayfada reklam, analiz ve izleme aracı yoktur.</p>
  <p>© 2026 Beyusoft · Server Doğan. Apple, App Store, iPhone ve Apple Watch, Apple Inc.’in ticari markalarıdır.</p>
</footer>
</div>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", required=True, help="https://omegafi.github.io/beyusoft (sonunda / olmadan)")
    dom = ap.parse_args().domain.rstrip("/")
    d = read_apps()
    for key, a in d["APPS"].items():
        out = ROOT / key
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(page(key, a, d["ICONS"], dom), encoding="utf-8")
    print("yazıldı:", ", ".join(f"{k}/index.html" for k in d["APPS"]))


if __name__ == "__main__":
    main()
