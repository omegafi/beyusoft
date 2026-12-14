#!/usr/bin/env python3
"""Generates the privacy, terms and support pages of the site.

Edit the texts below and run:  python3 tools/build_legal.py
Pages are written to website/legal/.
"""
import html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "legal")
UPDATED = {"tr": "23 Kasım 2026", "en": "November 23, 2026"}
OWNER = "Server Doğan"
LOCATION = {"tr": "Düzce, Türkiye", "en": "Düzce, Türkiye"}

APPS = {
    "daysgo": {
        "name": "DaysGo",
        "email": "support@serverdogan.com",
        "icon": "../assets/daysgo-icon.png",
        "store": "https://apps.apple.com/app/id6742336109",
        "data": {
            "tr": ["Etkinliklerin, tarihlerin, notların, renk ve simge seçimlerin, hatırlatma ayarların ve uygulama tercihlerin."],
            "en": ["Your events, dates, notes, color and icon choices, reminder settings and app preferences."],
        },
        "features": {
            "tr": [
                "Widget'lar, Canlı Etkinlikler ve Apple Watch uygulaması bu verileri yalnızca senin cihazların arasında, Apple'ın sistem özellikleriyle (uygulama grubu ve iPhone ile Apple Watch arasındaki bağlantı) kullanır.",
                "Hatırlatmalar cihazında planlanan yerel bildirimlerdir. Bir sunucudan gönderilmez.",
                "Yedekleme dosyasını sen oluşturursun ve nereye kaydedeceğine sen karar verirsin. Uygulama kilidi (PIN) yalnızca cihazında saklanır.",
            ],
            "en": [
                "Widgets, Live Activities and the Apple Watch app use this data only between your own devices, through Apple's system features (an app group and the connection between your iPhone and Apple Watch).",
                "Reminders are local notifications scheduled on your device. Nothing is sent from a server.",
                "You create backup files yourself and choose where to save them. The app lock (PIN) is stored only on your device.",
            ],
        },
        "paid": True,
    },
    "habitom": {
        "name": "Habitom",
        "email": "habitro2026@gmail.com",
        "icon": "../assets/habitom-icon.png",
        "store": "https://apps.apple.com/app/id6761863172",
        "data": {
            "tr": ["Alışkanlıkların, tamamlama kayıtların, seri ve kupa bilgilerin, hatırlatma ayarların ve uygulama tercihlerin."],
            "en": ["Your habits, completion records, streak and trophy progress, reminder settings and app preferences."],
        },
        "features": {
            "tr": [
                "Widget'lar ve Dynamic Island bu verileri cihazındaki uygulama grubu üzerinden okur.",
                "Hatırlatmalar cihazında planlanan yerel bildirimlerdir. Bir sunucudan gönderilmez.",
                "JSON yedeğini sen dışa aktarırsın ve nereye kaydedeceğine sen karar verirsin.",
            ],
            "en": [
                "Widgets and the Dynamic Island read this data through an app group on your device.",
                "Reminders are local notifications scheduled on your device. Nothing is sent from a server.",
                "You export JSON backups yourself and choose where to save them.",
            ],
        },
        "paid": True,
    },
    "tartio": {
        "name": "Tartio",
        "email": "support@serverdogan.com",
        "icon": "../assets/tartio-icon.png",
        "store": None,
        "data": {
            "tr": ["Kilo kayıtların, boy ve vücut ölçülerin, hedeflerin, öğün, su ve oruç kayıtların, isteğe bağlı olarak öğünlere eklediğin fotoğraflar ve uygulama tercihlerin."],
            "en": ["Your weight entries, height and body measurements, goals, meal, water and fasting records, photos you choose to attach to meals, and app preferences."],
        },
        "features": {
            "tr": [
                "Fotoğraftan kalori tahmini cihazında çalışır. Fotoğraflar bir sunucuya gönderilmez.",
                "Kayıtlı yiyeceklerinde olmayan bir ürünün barkodunu okuttuğunda, ürün bilgisini bulmak için yalnızca barkod numarası Open Food Facts'e (openfoodfacts.org) gönderilir. Hesap, öğün, kilo veya cihaz kimliği gönderilmez. Bu aramayı Ayarlar → Ürün veritabanı bölümünden kapatabilirsin.",
                "Hatırlatmalar cihazında planlanan yerel bildirimlerdir. Verilerini Ayarlar → Verilerini dışa aktar ile CSV olarak alabilirsin.",
                "Tartio tıbbi bir cihaz değildir ve tıbbi tavsiye vermez. Sağlıkla ilgili kararlar için bir uzmana danış.",
            ],
            "en": [
                "Calorie estimates from photos run on your device. Photos are not sent to a server.",
                "When you scan the barcode of a product that is not in your saved foods, only the barcode number is sent to Open Food Facts (openfoodfacts.org) to look up the product. No account, meal, weight or device identifier is sent. You can turn this lookup off in Settings → Product database.",
                "Reminders are local notifications scheduled on your device. You can export your data as CSV from Settings → Export your data.",
                "Tartio is not a medical device and does not give medical advice. Talk to a professional for health decisions.",
            ],
        },
        "paid": False,
    },
}

T = {
    "privacy": {"tr": "Gizlilik politikası", "en": "Privacy policy"},
    "terms": {"tr": "Kullanım koşulları", "en": "Terms of use"},
    "support": {"tr": "Destek", "en": "Support"},
    "updated": {"tr": "Son güncelleme", "en": "Last updated"},
    "back": {"tr": "Ana sayfa", "en": "Home"},
}


def p(items):
    return "".join(f"<p>{x}</p>" for x in items)


def ul(items):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def privacy_body(key, a, lang):
    n, mail = a["name"], a["email"]
    m = f'<a href="mailto:{mail}">{mail}</a>'
    if lang == "tr":
        s = [
            ("Kısaca", p([f"{n} senden kişisel veri toplamaz. Hesap açman gerekmez. Girdiğin her şey yalnızca cihazında saklanır ve bize ya da üçüncü taraflara gönderilmez. Uygulamada reklam, analiz veya izleme aracı yoktur."])),
            ("Cihazında saklanan veriler", p(a["data"]["tr"]) + p(["Bu veriler uygulamanın çalışması için cihazında tutulur. Bunlara bizim erişimimiz yoktur."])),
            ("Uygulamanın özellikleri ve verilerin", ul(a["features"]["tr"])),
        ]
        if a["paid"]:
            s.append(("Satın almalar", p(["Abonelik ve tek seferlik satın almalar Apple tarafından App Store üzerinden işlenir. Ödeme bilgilerini görmeyiz ve saklamayız. Uygulama yalnızca hangi planın etkin olduğunu doğrulamak için Apple'ın StoreKit sistemini kullanır."])))
        s += [
            ("Verilerini silmek", p([f"Uygulamadaki kayıtları istediğin zaman silebilirsin. Uygulamayı cihazından kaldırdığında, cihazında saklanan tüm {n} verileri de silinir. Senin oluşturduğun yedek dosyaları kendi kontrolündedir."])),
            ("Çocuklar", p([f"{n} genel kullanıcılar için tasarlanmıştır ve kimseden kişisel veri toplamaz. Buna 13 yaşından küçük çocuklar da dahildir."])),
            ("Değişiklikler", p(["Bu politikayı güncellersek değişikliği bu sayfada yayımlar ve yukarıdaki tarihi değiştiririz."])),
            ("İletişim", p([f"Sorularını {m} adresine yazabilirsin. Geliştirici: {OWNER}, {LOCATION['tr']}."])),
        ]
    else:
        s = [
            ("In short", p([f"{n} does not collect personal data from you. You don't need an account. Everything you enter is stored only on your device and is not sent to us or to third parties. The app has no ads, analytics or tracking tools."])),
            ("Data stored on your device", p(a["data"]["en"]) + p(["This data is kept on your device so the app can work. We have no access to it."])),
            ("App features and your data", ul(a["features"]["en"])),
        ]
        if a["paid"]:
            s.append(("Purchases", p(["Subscriptions and one-time purchases are processed by Apple through the App Store. We never see or store your payment details. The app only uses Apple's StoreKit to check which plan is active."])))
        s += [
            ("Deleting your data", p([f"You can delete records in the app at any time. Removing the app from your device deletes all {n} data stored on it. Backup files you created stay under your control."])),
            ("Children", p([f"{n} is made for a general audience and collects no personal data from anyone, including children under 13."])),
            ("Changes", p(["If we update this policy, we will publish the change on this page and update the date above."])),
            ("Contact", p([f"Send your questions to {m}. Developer: {OWNER}, {LOCATION['en']}."])),
        ]
    return s


def terms_body(key, a, lang):
    n, mail = a["name"], a["email"]
    m = f'<a href="mailto:{mail}">{mail}</a>'
    eula = '<a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Apple Standard EULA</a>'
    if lang == "tr":
        s = [
            ("Kabul", p([f"{n} uygulamasını indirerek veya kullanarak bu koşulları kabul etmiş olursun. Uygulama App Store üzerinden dağıtılır ve {eula} ile birlikte geçerlidir. İkisi çeliştiğinde Apple'ın koşulları önceliklidir."])),
            ("Kullanım", p([f"{n}'u kişisel ve ticari olmayan amaçlarla kullanabilirsin. Uygulamayı kopyalamak, tersine mühendislik yapmak veya yeniden dağıtmak yasaktır."])),
        ]
        if a["paid"]:
            s.append(("Abonelikler ve satın almalar", ul([
                "Ücretli planlar App Store hesabın üzerinden faturalandırılır.",
                "Abonelikler, dönem bitmeden en az 24 saat önce iptal edilmezse otomatik olarak yenilenir. Aboneliklerini App Store hesap ayarlarından yönetebilir ve iptal edebilirsin.",
                "İade talepleri Apple'ın iade politikasına tabidir ve Apple üzerinden yapılır.",
                "Satın almalarını uygulamadaki Satın Alımları Geri Yükle seçeneğiyle yeni bir cihaza taşıyabilirsin.",
            ])))
        s += [
            ("Verilerin", p(["Verilerin cihazında saklanır. Cihaz kaybı veya uygulamanın silinmesi gibi durumlara karşı yedek almak senin sorumluluğundadır. Ayrıntılar için gizlilik politikasına bak."])),
            ("Sorumluluk", p([f"{n} \"olduğu gibi\" sunulur. Uygulamanın kesintisiz veya hatasız çalışacağını garanti etmeyiz. Yasaların izin verdiği ölçüde, uygulamanın kullanımından doğan dolaylı zararlardan sorumlu değiliz."])),
        ]
        if key == "tartio":
            s.append(("Sağlık uyarısı", p(["Tartio tıbbi bir cihaz değildir ve tıbbi tavsiye vermez. Kalori ve besin değerleri tahminidir. Beslenme, kilo veya oruçla ilgili kararlar için bir sağlık uzmanına danış."])))
        s += [
            ("Değişiklikler", p(["Bu koşulları güncelleyebiliriz. Güncel sürüm her zaman bu sayfadadır."])),
            ("Uygulanacak hukuk", p(["Bu koşullar Türkiye Cumhuriyeti hukukuna tabidir."])),
            ("İletişim", p([f"Sorularını {m} adresine yazabilirsin."])),
        ]
    else:
        s = [
            ("Acceptance", p([f"By downloading or using {n}, you agree to these terms. The app is distributed through the App Store and is also covered by the {eula}. Where they conflict, Apple's terms take precedence."])),
            ("Use", p([f"You may use {n} for personal, non-commercial purposes. Copying, reverse engineering or redistributing the app is not allowed."])),
        ]
        if a["paid"]:
            s.append(("Subscriptions and purchases", ul([
                "Paid plans are billed to your App Store account.",
                "Subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period. You can manage and cancel them in your App Store account settings.",
                "Refunds follow Apple's refund policy and are requested through Apple.",
                "You can move purchases to a new device with Restore Purchases in the app.",
            ])))
        s += [
            ("Your data", p(["Your data is stored on your device. Keeping backups in case you lose your device or delete the app is your responsibility. See the privacy policy for details."])),
            ("Liability", p([f"{n} is provided \"as is\". We don't guarantee that it will run without interruption or errors. To the extent permitted by law, we are not liable for indirect damages arising from its use."])),
        ]
        if key == "tartio":
            s.append(("Health notice", p(["Tartio is not a medical device and does not give medical advice. Calorie and nutrition values are estimates. Talk to a healthcare professional before making decisions about diet, weight or fasting."])))
        s += [
            ("Changes", p(["We may update these terms. The current version is always on this page."])),
            ("Governing law", p(["These terms are governed by the laws of the Republic of Türkiye."])),
            ("Contact", p([f"Send your questions to {m}."])),
        ]
    return s


def support_body(lang):
    rows = []
    for k, a in APPS.items():
        m = f'<a href="mailto:{a["email"]}">{a["email"]}</a>'
        links = f'<a href="{k}-privacy.html">{T["privacy"][lang]}</a> · <a href="{k}-terms.html">{T["terms"][lang]}</a>'
        rows.append(f'<div class="app-row"><img src="{a["icon"]}" alt=""><div><b>{a["name"]}</b><span>{m}</span><span>{links}</span></div></div>')
    if lang == "tr":
        faq = [
            ("Satın aldığım planı yeni telefonumda nasıl geri alırım?", "Aynı Apple Kimliği ile giriş yap, uygulamada Ayarlar'ı aç ve Satın Alımları Geri Yükle'ye dokun."),
            ("Aboneliğimi nasıl iptal ederim?", "iPhone'da Ayarlar → adın → Abonelikler bölümünden uygulamayı seç ve aboneliği iptal et. İade talepleri Apple üzerinden yapılır."),
            ("Verilerim neden yeni telefonuma gelmedi?", "Verilerin yalnızca cihazında saklanır. Eski cihazda uygulamanın yedekleme veya dışa aktarma seçeneğiyle bir yedek al, sonra yeni cihazda içe aktar."),
            ("Bildirimler gelmiyor.", "iPhone'da Ayarlar → Bildirimler bölümünden uygulamanın bildirimlerine izin verildiğini ve Odak modunun onları engellemediğini kontrol et."),
        ]
        intro = "Bir sorun mu yaşıyorsun ya da bir fikrin mi var? İlgili uygulamanın adresine yaz, genellikle birkaç gün içinde yanıt veririm."
        faqh = "Sık sorulanlar"
    else:
        faq = [
            ("How do I get my purchase back on a new phone?", "Sign in with the same Apple ID, open Settings in the app and tap Restore Purchases."),
            ("How do I cancel my subscription?", "On your iPhone, go to Settings → your name → Subscriptions, pick the app and cancel. Refunds are requested through Apple."),
            ("Why didn't my data move to my new phone?", "Your data is stored only on your device. Make a backup or export on your old device, then import it on the new one."),
            ("I'm not getting notifications.", "On your iPhone, check Settings → Notifications to make sure the app is allowed to notify you and that a Focus mode isn't silencing it."),
        ]
        intro = "Having a problem or got an idea? Write to the address for the app. I usually reply within a few days."
        faqh = "Common questions"
    body = f'<p class="lead">{intro}</p>' + "".join(rows)
    body += f"<h2>{faqh}</h2>" + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
    return body


CSS = """
:root{--ink:#000;--muted:#5b5f58;--line:#e4e6e1;--round:ui-rounded,"SF Pro Rounded","Arial Rounded MT Bold",system-ui,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fff;color:var(--ink);font:400 17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit;text-underline-offset:3px}
:focus-visible{outline:3px solid currentColor;outline-offset:3px;border-radius:8px}
.wrap{max-width:720px;margin:0 auto;padding:0 clamp(20px,5vw,40px)}
nav{display:flex;justify-content:space-between;align-items:center;padding:22px 0;font-size:15px;color:var(--muted)}
nav a{text-decoration:none}
.lang{border:0;background:#f2f3f1;color:var(--ink);font:600 13px/1 inherit;padding:9px 13px;border-radius:99px;cursor:pointer}
header{padding:clamp(28px,6vw,56px) 0 28px;border-bottom:1px solid var(--line);margin-bottom:8px}
.app{display:flex;align-items:center;gap:12px;margin-bottom:20px;color:var(--muted);font-size:15px}
.app img{width:44px;height:44px;border-radius:11px}
h1{font-family:var(--round);font-weight:900;font-size:clamp(34px,7vw,56px);letter-spacing:-.02em;line-height:1}
.date{color:var(--muted);font-size:15px;margin-top:12px}
h2{font-family:var(--round);font-weight:800;font-size:20px;margin:36px 0 8px}
p,li{color:#22251f}
p+p{margin-top:12px}
ul{padding-left:20px;display:grid;gap:8px}
.lead{font-size:19px;margin:28px 0 8px}
.app-row{display:flex;gap:14px;align-items:center;padding:18px 0;border-bottom:1px solid var(--line)}
.app-row img{width:52px;height:52px;border-radius:12px}
.app-row b{display:block;font-family:var(--round);font-weight:800}
.app-row span{display:block;font-size:15px;color:var(--muted)}
details{border-bottom:1px solid var(--line);padding:16px 0}
summary{cursor:pointer;font-weight:600}
details p{margin-top:10px}
footer{margin:64px 0 40px;font-size:14px;color:var(--muted);display:flex;gap:18px;flex-wrap:wrap}
[data-l]{display:none}
html[lang=tr] [data-l=tr],html[lang=en] [data-l=en]{display:block}
footer [data-l]{display:none}
html[lang=tr] footer [data-l=tr],html[lang=en] footer [data-l=en]{display:inline}
"""

SCRIPT = """<script>
(function(){var l;try{l=localStorage.getItem("lang")}catch(e){}
if(!l)l=(navigator.language||"").toLowerCase().indexOf("tr")===0?"tr":"en";
var b=document.getElementById("lang");function set(x){l=x;document.documentElement.lang=x;b.textContent=x==="tr"?"EN":"TR"}
set(l);b.onclick=function(){set(l==="tr"?"en":"tr");try{localStorage.setItem("lang",l)}catch(e){}}})();
</script>"""


def page(fname, title_tr, title_en, blocks_tr, blocks_en, app=None, dated=True):
    def block(lang, title, blocks):
        head = ""
        if app:
            head = f'<div class="app"><img src="{app["icon"]}" alt=""><span>{app["name"]}</span></div>'
        date = f'<p class="date">{T["updated"][lang]}: {UPDATED[lang]}</p>' if dated else ""
        if isinstance(blocks, str):
            content = blocks
        else:
            content = "".join(f"<h2>{h}</h2>{b}" for h, b in blocks)
        return f'<div data-l="{lang}"><header>{head}<h1>{title}</h1>{date}</header>{content}</div>'

    others = " ".join(
        f'<a href="{k}-privacy.html">{a["name"]}</a>' for k, a in APPS.items()
    )
    doc = f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title_tr)} · {OWNER}</title>
<link rel="icon" href="../assets/habitom-icon.png">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<nav><a href="../index.html">{OWNER}'ın iOS uygulamaları</a><button class="lang" id="lang">EN</button></nav>
{block("tr", title_tr, blocks_tr)}
{block("en", title_en, blocks_en)}
<footer><a href="../index.html"><span data-l="tr">Ana sayfa</span><span data-l="en">Home</span></a><a href="support.html"><span data-l="tr">Destek</span><span data-l="en">Support</span></a><span>© 2026 {OWNER}</span></footer>
</div>
{SCRIPT}
</body>
</html>
"""
    with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
        f.write(doc)


os.makedirs(OUT, exist_ok=True)
for k, a in APPS.items():
    page(f"{k}-privacy.html", f"{a['name']} gizlilik politikası", f"{a['name']} privacy policy",
         privacy_body(k, a, "tr"), privacy_body(k, a, "en"), app=a)
    page(f"{k}-terms.html", f"{a['name']} kullanım koşulları", f"{a['name']} terms of use",
         terms_body(k, a, "tr"), terms_body(k, a, "en"), app=a)
page("support.html", "Destek", "Support", support_body("tr"), support_body("en"), dated=False)
print("written:", sorted(os.listdir(OUT)))
