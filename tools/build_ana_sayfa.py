#!/usr/bin/env python3
"""Ana sayfayı iki dilde üretir: index.html (İngilizce, varsayılan) ve tr/index.html (Türkçe).

Şablon: tools/ana_sayfa.html. Uygulama metinleri: tools/data/apps.<dil>.json, simgeler:
tools/data/icons.json. İngilizce sayfada bir ekranın İngilizcesi varsa (assets/shots/<ad>-en.jpg)
o kullanılır, yoksa Türkçesi.

  python3 tools/build_ana_sayfa.py
"""
import html, json, pathlib
from dil import DOMAIN, redirect_script, alternates, switch_link

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "assets" / "shots"

S = {
    "tr": dict(
        lang="tr", locale="tr_TR",
        title="Beyusoft · Habitom ve DaysGo, iPhone uygulamaları",
        desc="Habitom ile alışkanlıklarını her gün işaretle, DaysGo ile önemli günlere kalan süreyi say. Ekranları ve widget'ları tek tek gez.",
        og_title="Beyusoft: Habitom ve DaysGo",
        og_desc="Her günün tikini Habitom tutar, önemli günlere kalan süreyi DaysGo sayar.",
        a_home="Beyusoft ana sayfa", a_app="Uygulama", a_theme="Temayı değiştir",
        a_chips="Özellikler: dokun, ekranlarını gör", a_shots_role="ekran görüntüleri",
        a_shots="Ekranlar: yana kaydır ya da ok tuşlarını kullan", a_prev="Önceki ekran", a_next="Sonraki ekran",
        a_close="Kapat", a_prevf="Önceki özellik", a_nextf="Sonraki özellik",
        hint="Bir özelliğe dokun, ekranını ve ayrıntısını gör.",
        trust="<b>Hesap yok, takip yok.</b> Habitom ve DaysGo kişisel veri toplamaz; girdiğin her şey yalnızca iPhone’unda kalır. Reklam, analiz ve izleme aracı yoktur.",
        f_habitom="Habitom sayfası", f_daysgo="DaysGo sayfası", f_privacy="Gizlilik politikası",
        f_terms="Kullanım koşulları", f_support="Destek ve sık sorulanlar", f_tools="Ücretsiz gün hesaplama araçları",
        tools_href="../araclar/",
        subs="<b>Abonelikler.</b> Premium ve Pro abonelikleri, dönem bitmeden en az 24 saat önce iptal edilmezse kendiliğinden yenilenir; ücret Apple Kimliği hesabından alınır. Aboneliği iPhone’da Ayarlar → adın → Abonelikler bölümünden yönetebilir ya da iptal edebilirsin. Satın alımları yeni telefonda uygulamanın Ayarlar ekranındaki Satın Alımları Geri Yükle ile geri alırsın.",
        copy="© 2026 Beyusoft · Server Doğan. Apple, App Store, iPhone ve Apple Watch, Apple Inc.’in ticari markalarıdır.",
        T=dict(shot="%n. ekran: ", one="Tek ekran", until="gün sonra %y.", hab_c="Yılbaşını bekleme; zincire bugün başla.",
               dg_c="DaysGo saniyesine kadar böyle sayar.", h="saat", m="dakika", s="saniye",
               aria_c="%y yılına %d gün", screen="%s ekranı",
               more={"habitom": "Habitom’un bütün özellikleri", "daysgo": "DaysGo’nun bütün özellikleri"}),
    ),
    "en": dict(
        lang="en", locale="en_US",
        title="Beyusoft · Habitom and DaysGo, iPhone apps",
        desc="Check off your habits every day with Habitom, and count the days to the moments that matter with DaysGo. Browse every screen and widget.",
        og_title="Beyusoft: Habitom and DaysGo",
        og_desc="Habitom keeps your daily checks, DaysGo counts the days to what matters.",
        a_home="Beyusoft home", a_app="App", a_theme="Change theme",
        a_chips="Features: tap to see the screens", a_shots_role="screenshots",
        a_shots="Screens: swipe or use the arrow keys", a_prev="Previous screen", a_next="Next screen",
        a_close="Close", a_prevf="Previous feature", a_nextf="Next feature",
        hint="Tap a feature to see its screen and details.",
        trust="<b>No account, no tracking.</b> Habitom and DaysGo collect no personal data; everything you enter stays on your iPhone. No ads, analytics or tracking tools.",
        f_habitom="Habitom page", f_daysgo="DaysGo page", f_privacy="Privacy policy",
        f_terms="Terms of use", f_support="Support and FAQ", f_tools="Free day counter tools",
        tools_href="calculators/",
        subs="<b>Subscriptions.</b> Premium and Pro subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period; payment is charged to your Apple Account. Manage or cancel on your iPhone under Settings → your name → Subscriptions. On a new phone, use Restore Purchases in the app’s Settings.",
        copy="© 2026 Beyusoft · Server Doğan. Apple, App Store, iPhone and Apple Watch are trademarks of Apple Inc.",
        T=dict(shot="Screen %n: ", one="Single screen", until="days until %y.", hab_c="Don’t wait for New Year; start your chain today.",
               dg_c="DaysGo counts like this, down to the second.", h="hours", m="minutes", s="seconds",
               aria_c="%d days until %y", screen="%s screen",
               more={"habitom": "All Habitom features", "daysgo": "All DaysGo features"}),
    ),
}


def localize_shots(apps, lang):
    """İngilizce sayfada <ad>-en.jpg varsa onu kullan."""
    if lang != "en":
        return apps
    def sw(name):
        return name + "-en" if name and (SHOTS / f"{name}-en.jpg").exists() else name
    for a in apps.values():
        for f in a["f"]:
            for s in f["s"]:
                s[0] = sw(s[0])
                if len(s) > 2 and s[2]:
                    s[2] = sw(s[2])
        for x in a["all"]:
            x[4] = sw(x[4])
    return apps


def build(lang):
    st = S[lang]
    tpl = (ROOT / "tools" / "ana_sayfa.html").read_text(encoding="utf-8")
    apps = localize_shots(json.loads((ROOT / "tools" / "data" / f"apps.{lang}.json").read_text(encoding="utf-8")), lang)
    icons = json.loads((ROOT / "tools" / "data" / "icons.json").read_text(encoding="utf-8"))
    en_url, tr_url = f"{DOMAIN}/", f"{DOMAIN}/tr/"
    h = apps["habitom"]
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    v = {k: x for k, x in st.items() if k != "T"}
    v.update(
        P="" if lang == "en" else "../",
        url=en_url if lang == "en" else tr_url,
        alternates=alternates(en_url, tr_url),
        langscript=redirect_script(lang, "tr/" if lang == "en" else "../"),
        switch=switch_link(lang, "tr/" if lang == "en" else "../"),
        h_title=html.escape(h["title"]), h_lede=html.escape(h["lede"]), h_href=h["href"],
        h_cta=html.escape(h["cta"]), h_plan=html.escape(h["plan"]), h_hook=html.escape(h["f"][0]["h"]),
        more_habitom=st["T"]["more"]["habitom"],
        icons_json=js(icons), apps_json=js(apps), t_json=js(st["T"]),
    )
    for k in ("title", "desc", "og_title", "og_desc"):
        v[k] = html.escape(v[k])
    out = tpl
    for k, x in v.items():
        out = out.replace("{{" + k + "}}", str(x))
    assert "{{" not in out, out[out.index("{{"):out.index("{{") + 40]
    dest = ROOT / ("index.html" if lang == "en" else "tr/index.html")
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out, encoding="utf-8")
    return dest.relative_to(ROOT)


if __name__ == "__main__":
    print("yazıldı:", ", ".join(str(build(l)) for l in ("en", "tr")))
