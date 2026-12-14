#!/usr/bin/env python3
"""Her uygulama için arama motorunun okuyabileceği ayrı sayfa üretir: habitom/, daysgo/.

Tartio yayına girene kadar sitede yok. Geri eklemek için: META'ya tartio girdisi, ana sayfaya
APPS.tartio ve legal/tartio-*.html (hepsi commit 9b04def'te duruyor).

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
}
APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.37 12.6c-.02-2.2 1.8-3.26 1.88-3.31-1.02-1.5-2.62-1.7-3.19-1.72-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.19-1.54 2.67-.39 6.63 1.11 8.8.73 1.06 1.6 2.25 2.75 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.88.69 1.19-.02 1.94-1.08 2.67-2.14.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.31-.89-2.33-3.57zM14.18 6.13c.61-.74 1.02-1.76.91-2.78-.88.04-1.94.59-2.57 1.32-.56.65-1.06 1.69-.93 2.69.98.08 1.98-.5 2.59-1.23z"/></svg>'

# Uygulama sayfasına özel ayrıntılı bölümler. Ana sayfadaki kısa anlatımın yerine geçenler SKIP'te.
# Kaynak: kod taraması (Habitom 0dd7eac, DaysGo 658f377) ve kasadaki Habitom envanteri.
SKIP = {"habitom": {"Widget", "İstatistik ve kupalar"}, "daysgo": {"Widget ve Dinamik Ada"}}
Y, N = "✓", "–"
DETAIL = {
    "habitom": [
        dict(id="widgetlar", nav="Widget’lar", label="Ana ekran widget’ları · Pro",
             h="Uygulamayı açmadan işaretle.",
             d="Üç widget ailesi var, toplam altı boyut. Her widget’a ayrı bir alışkanlık seçersin; aynı ekranda su, kitap ve yürüyüş yan yana durabilir. Widget üstündeki düğmeler çalışır: dokununca kayıt düşer, uygulama açılmaz.",
             items=[("Alışkanlık Takvimi · küçük, orta, büyük", "Seçtiğin alışkanlığın haftası ya da ayı. Görünüm modu Otomatik, Haftalık ya da Aylık. Büyük boyutta ay ızgarasının altında toplam, en iyi seri ve mevcut seri."),
                    ("Düğmeler widget’ın üstünde", "Göreve ✓, sayaca ＋ (son kullandığın adım kadar artar), zamanlayıcıya ▶ ⏸ ↺. Geçmiş bir güne dokunup o günü de işaretleyebilirsin."),
                    ("Yıllık Takvim · orta, büyük", "GitHub tarzı ızgara. Orta boyutta son 24 hafta, büyükte son 12 ay. Kısmen yapılan günler açık, tamamlananlar dolu ton."),
                    ("Haftalık Alışkanlıklar · orta", "Üç alışkanlığın haftası alt alta, her birinde “Haftalık: 2/4” gibi hedef. Karelere dokunarak tamamlarsın."),
                    ("Geçmişe bak", "Widget yalnız bugünü göstermek zorunda değil: “Gösterilecek Tarih” ile 1–4 hafta, 1–6 ay ya da 1–2 yıl önceye bakar.")],
             shots=[("habitom-widget-buyuk", "Büyük Alışkanlık Takvimi: Su İç, ay görünümü, 6/8 ve ＋ düğmesi", 677, 700, "plain"),
                    ("habitom-widget", "Orta boy Yıllık Takvim ve haftalık Alışkanlık Takvimi", 600, 1304, ""),
                    ("habitom-widget-ayar", "Widget ayarı: alışkanlık, görünüm modu, tarih", 600, 600, "plain")]),
        dict(id="canli-etkinlik", nav="Kilit ekranı", label="Kilit ekranı ve Dinamik Ada · ücretsiz",
             h="Süren alışkanlık kilit ekranında.",
             d="Zamanlayıcıyı başlatınca Canlı Etkinlik kendiliğinden açılır. Görev ve sayaç türündeki alışkanlıkları da detay ekranından Dinamik Ada’ya sabitleyebilirsin. Bu özellik ücretsiz sürümde de var.",
             items=[("Zamanlayıcı", "Kilit ekranında saniye saniye akan süre; geri sayımda son 60 saniye kırmızı. Duraklat, sürdür, sıfırla; süre dolunca “Tamamla”."),
                    ("Sayaç", "“4/8 bardak” gibi ilerleme ve − / ＋ düğmeleri. Telefonun kilidini açmadan bir bardak daha eklersin."),
                    ("Görev", "“Henüz yapılmadı” ya da “Tamamlandı ✓”; tek dokunuşla tamamla ya da geri al."),
                    ("Dinamik Ada", "Küçük halde ilerleme halkası ve süre; dokunup genişletince ad, durum, büyük değer, ilerleme çubuğu ve düğmeler."),
                    ("27 zamanlayıcı sesi", "Süre dolunca seçtiğin ses çalar; ileri sayımda hedefi aşabilirsin, sayaç durmaz.")],
             shots=[]),
        dict(id="istatistikler", nav="İstatistikler", label="İstatistikler · Pro",
             h="Hangi gün aksıyorsun, hangi hafta iyiydi?",
             d="İstatistik ekranı altı bölümden oluşur. Bölümlerin sırasını değiştirebilir, istemediğini gizleyebilirsin. Her alışkanlığın detay ekranında ayrıca kendi takvimi ve serisi var.",
             items=[("Özet", "Bugün, Bu Ay, Aktif Seri ve Toplam Gün dört kutuda."),
                    ("Haftalık Performans", "Hafta seçersin; yedi gün çubuk grafikte. Haftanın en iyi günü ve önceki haftaya göre gelişim yazar."),
                    ("Son 30 Gün Trendi", "Her gün bir çubuk. Bir güne dokununca o günün listesi açılır, eksik kalanı orada görürsün."),
                    ("Yıllık Aktivite Haritası", "Bütün yıl tek ızgarada, yedi ton. Üstünde kaç aktif gün olduğu yazar."),
                    ("Genel Performans", "Toplam tamamlanan ve planlanan, genel başarı yüzdesi ve en verimli günün."),
                    ("Karşılaştırma", "Bu hafta geçen haftayla, bu ay geçen ayla yan yana; seri istatistikleri.")],
             shots=[("habitom-istat-ozet", "Özet ve Haftalık Performans", 600, 1303, ""),
                    ("habitom-istat-trend", "Son 30 Gün Trendi ve Yıllık Aktivite Haritası", 600, 1303, ""),
                    ("habitom-istat-genel", "Genel Performans ve Karşılaştırma", 600, 1303, "")]),
        dict(id="basarilar", nav="Başarılar", label="Başarılar ve puan",
             h="Her tamamlama puan, her seri rozet.",
             d="Her tamamlama 10 puan getirir; seri sürdükçe 50 puana kadar bonus eklenir. Yeni bir rozet açılınca konfeti patlar. Puanı ve rozeti ücretsiz sürümde de kazanırsın; rozet listesini ve toplam puanı görmek Pro ile.",
             items=[("21 rozet, dört grup", "6 seri, 3 hedef, 4 tamamlama ve 8 kupa rozeti. Kazanılmayanlar soluk ve kilitli durur, ne kadar puan getirdiği altında yazar."),
                    ("Seri rozetleri", "Haftalık Seri’den 100 Gün Seri’ye: 50, 100, 150, 250, 500 ve 1.000 puan."),
                    ("Kupalar", "Bronz, Gümüş ve Altın Kupa, Yıldız, Elmas, Taç, Roket ve Hedef."),
                    ("Son kazanılanlar", "Hangi rozeti hangi gün, hangi alışkanlıkla aldığın listede.")],
             shots=[("habitom-basarilar", "Seri ve kupa rozetleri; kilitliler soluk", 600, 1303, ""),
                    ("habitom-basarilar-koyu", "Başarılar ekranı, koyu tema", 600, 1304, "")]),
        dict(id="ucretsiz-pro", nav="Ücretsiz ve Pro", label="Ücretsiz ve Pro",
             h="Ücretsiz ne var, Pro ne katar?",
             d="Ücretsiz sürüm süresiz; hesap açmadan kullanırsın. Pro yıllık (7 gün ücretsiz deneme), aylık ya da ömür boyu tek ödeme.",
             table=[("Aktif alışkanlık", "3", "Sınırsız"),
                    ("Görev, sayaç ve zamanlayıcı", Y, Y),
                    ("Seri, hafta / ay / yıl takvimi", Y, Y),
                    ("110 hazır alışkanlık şablonu", Y, Y),
                    ("Kilit ekranı ve Dinamik Ada", Y, Y),
                    ("Sabah, öğle, akşam ve gün sonu bildirimleri", Y, Y),
                    ("Puan ve rozet kazanma", Y, Y),
                    ("Ana ekran widget’ları", N, Y),
                    ("Ayrıntılı istatistikler", N, Y),
                    ("Rozet listesi ve toplam puan", N, Y),
                    ("Haftalık, aylık, yıllık gün hedefi; toplam miktar hedefi", N, Y),
                    ("Alışkanlığa özel hatırlatıcı", N, Y),
                    ("Arşiv, yedekleme ve dışa aktarma", N, Y),
                    ("Tema, uygulama ve arka plan rengi", N, Y)]),
    ],
    "daysgo": [
        dict(id="widgetlar", nav="Widget’lar", label="Widget’lar · Pro",
             h="Ana ekranda, kilit ekranında, saatte.",
             d="DaysGo’nun beş widget’ı var. Tek etkinlik gösteren widget’ı bir etkinliğe sabitleyebilir ya da “en yakın etkinlik” seçeneğiyle sırası geleni kendiliğinden göstermesini sağlayabilirsin.",
             items=[("Yaklaşan Etkinlik · küçük, orta", "Tek etkinlik, büyük sayıyla: kaç gün kaldığı ya da kaç gün geçtiği."),
                    ("Kilit ekranı · yuvarlak, dikdörtgen, satır", "Yuvarlakta kalan süre bir halka olarak dolar; dikdörtgende ad ve gün; satırda saatin üstünde tek cümle."),
                    ("Yaklaşan Etkinlikler listesi · orta, büyük", "Sıradaki etkinlikler: orta boyutta 3, büyükte 5."),
                    ("Son Eklenen Etkinlikler · orta, büyük", "En son eklediklerin, kalan günleriyle."),
                    ("Geçmiş etkinlikler · orta, büyük", "İki ayrı widget: üzerinden en çok gün geçenler (En Eski) ve en son geçenler (En Yeni). Bıraktığın sigaranın, evlilik yıl dönümünün sayacı burada.")],
             shots=[("daysgo-widget-tr", "Yaklaşan Etkinlikler ve Son Eklenen Etkinlikler widget’ları", 600, 1303, ""),
                    ("daysgo-ada-widget", "Dinamik Ada ilerleme çubuğuyla, altında widget’lar", 600, 1303, "")]),
        dict(id="canli-etkinlik", nav="Kilit ekranı", label="Canlı Etkinlik ve Dinamik Ada · Pro",
             h="Geri sayım kilit ekranında akar.",
             d="Bir etkinliği Canlı Etkinlik yapınca kalan süre kilit ekranında ve Dinamik Ada’da durur. İlerleme çubuğu güne doğru dolar; telefonun kilidini açmadan kaç gün kaldığını görürsün.",
             items=[],
             shots=[("daysgo-kilit-canli", "Kilit ekranında Ramazan Bayramı: 43 gün kaldı", 600, 1303, ""),
                    ("daysgo-ada-genis", "Dinamik Ada genişletilmiş görünüm", 600, 1303, "")]),
        dict(id="apple-watch", nav="Apple Watch", label="Apple Watch",
             h="Bileğinde de sayar.",
             d="Saat uygulaması etkinlik listeni gösterir. Kadran komplikasyonları yuvarlak, dikdörtgen, satır ve köşe biçiminde; sabitlediğin etkinliği ya da sıradakini gösterir.",
             items=[("Ücretsiz", "Saatte etkinlik listesi."), ("Pro", "Etkinlik detayı ve kadrana sabitleme.")], shots=[]),
        dict(id="etkinlikler", nav="Etkinlik ve hatırlatıcı", label="Etkinlik, hatırlatıcı, görünüm",
             h="Her önemli gün için hazır bir tür.",
             d="Doğum günü, yıl dönümü, sınav, bayram, tatil, sigarayı bırakma gibi 43 hazır etkinlik türü var; her biri kendi simgesi ve rengiyle gelir.",
             items=[("Hatırlatıcılar", "1, 3, 6 ve 12 saat; 1 gün, 1 hafta ve 1 ay önce. Ayrıca kendi seçtiğin bir zaman ve her gün hatırlatma. “Varsayılan Hatırlatıcılar” her yeni etkinliğe kendiliğinden eklenir."),
                    ("Üç görünüm", "Liste, ızgara ve kaydırmalı kartlar. Etkinlik detayında gün, saat, dakika ve saniye ayrı ayrı."),
                    ("Bayramlar kendiliğinden", "Ramazan ve Kurban Bayramı tarihleri hazır; her yıl kendin aramazsın."),
                    ("PIN kilidi ve yedek", "Uygulamayı PIN ile kilitle; etkinliklerini yedekle, geri yükle, dışa aktar."),
                    ("22 dil", "Türkçe dahil 22 dilde kullanılabilir.")], shots=[]),
        dict(id="ucretsiz-pro", nav="Ücretsiz ve Pro", label="Ücretsiz ve Pro",
             h="Ücretsiz ne var, Pro ne katar?",
             d="Ücretsiz sürüm süresiz ve hesap istemez. Pro yıllık ya da ömür boyu tek ödeme.",
             table=[("Etkinlik sayısı", "1", "Sınırsız"),
                    ("Geri ve ileri sayım, saniye saniye", Y, Y),
                    ("Hazır etkinlik türleri ve bayramlar", Y, Y),
                    ("Apple Watch", "Liste", "Liste, detay ve sabitleme"),
                    ("Gelişmiş bildirimler (özel, günlük, varsayılan)", N, Y),
                    ("Özel renk ve simge", N, Y),
                    ("Widget’lar", N, "Hepsi"),
                    ("Dinamik Ada ve kilit ekranı", N, Y),
                    ("PIN kilidi", N, Y),
                    ("Yedekleme, geri yükleme, dışa aktarma", N, Y)]),
    ],
}


def detail_html(blocks, pic):
    out = []
    for b in blocks:
        body = ""
        if b.get("items"):
            body += '<div class="specs">' + "".join(f"<article><h3>{e(t)}</h3><p>{e(x)}</p></article>" for t, x in b["items"]) + "</div>"
        if b.get("table"):
            rows = "".join(f"<tr><th scope=\"row\">{e(r[0])}</th><td>{e(r[1])}</td><td>{e(r[2])}</td></tr>" for r in b["table"])
            body += f'<div class="tbl"><table><thead><tr><th scope="col">Özellik</th><th scope="col">Ücretsiz</th><th scope="col">Pro</th></tr></thead><tbody>{rows}</tbody></table></div>'
        if b.get("shots"):
            figs = "".join(f'<figure class="{s[4]}">{pic(s)}<figcaption>{e(s[1])}</figcaption></figure>' for s in b["shots"])
            body += f'<div class="dpics n{len(b["shots"])}">{figs}</div>'
        out.append(f'<section class="detail" id="{b["id"]}"><p class="label">{e(b["label"])}</p><h2>{e(b["h"])}</h2><p class="lead">{e(b["d"])}</p>{body}</section>')
    jump = '<nav class="jump" aria-label="Bu sayfada">' + "".join(f'<a href="#{b["id"]}">{e(b["nav"])}</a>' for b in blocks) + "</nav>"
    return jump, "".join(out)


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
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 8px}
.jump a{font-size:14px;font-weight:600;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:6px 12px;color:var(--ink)}
.detail{padding:38px 0;border-top:1px solid var(--line);scroll-margin-top:12px}
.detail h2{margin:0 0 8px}
.detail .label{font-size:14px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:0 0 6px}
.specs{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:18px 0 0}
.specs article{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px 16px}
.specs h3{font-size:17px;margin:0 0 6px}
.specs p{font-size:15px;color:var(--muted);margin:0}
.dpics{display:grid;gap:16px;margin-top:22px;grid-template-columns:repeat(2,minmax(0,1fr));max-width:640px;align-items:start}
.dpics.n3{grid-template-columns:repeat(3,minmax(0,1fr));max-width:820px}
.dpics figure{margin:0}
.dpics figure.plain img{border:0;border-radius:22px;box-shadow:0 18px 40px -24px rgba(0,0,0,.55)}
.dpics img{display:block;width:100%;height:auto;border-radius:26px;border:5px solid #1c1e21;box-shadow:0 24px 60px -30px rgba(0,0,0,.6)}
.dpics figcaption{font-size:13px;color:var(--muted);margin-top:8px;line-height:1.35}
.tbl{overflow-x:auto;margin-top:18px}
.tbl table{border-collapse:collapse;width:100%;max-width:720px;font-size:15px}
.tbl th,.tbl td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left}
.tbl td{text-align:center;white-space:nowrap}
.tbl thead th{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
.tbl thead th:not(:first-child){text-align:center}
.tbl tbody th{font-weight:600}
@media (max-width:560px){.dpics.n3{grid-template-columns:repeat(2,minmax(0,1fr))}.tbl td{white-space:normal}}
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
    pic = lambda s, lazy=True: (f'<img src="../assets/shots/{s[0]}.jpg" width="{s[2] if len(s) > 3 and isinstance(s[2], int) else 600}" height="{s[3] if len(s) > 3 and isinstance(s[3], int) else 1304}" alt="{e(s[1])}"'
                                + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '>')
    hero_shot = a["f"][0]["s"][0]
    cta = (f'<a class="btn" href="{store(m, "site-" + key)}">{APPLE}{e(a["cta"])}</a>' if m["store_id"]
           else f'<span class="btn" aria-disabled="true">{e(a["cta"])}</span>')
    notice = ('<p class="notice"><b>Henüz yayında değil.</b> Tartio şu an geliştiriliyor; App Store’da yok. '
              'Ekranlar geliştirme sürümünden, demo verisiyle.</p>') if key == "tartio" else ""
    feats = []
    for i, f in enumerate(a["f"]):
        if f["c"] in SKIP.get(key, ()):
            continue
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
    jump, details = detail_html(DETAIL.get(key, []), pic)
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
{jump}
{''.join(feats)}
{details}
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
    for key in META:
        a = d["APPS"][key]
        out = ROOT / key
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(page(key, a, d["ICONS"], dom), encoding="utf-8")
    print("yazıldı:", ", ".join(f"{k}/index.html" for k in META))


if __name__ == "__main__":
    main()
