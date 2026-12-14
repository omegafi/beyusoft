#!/usr/bin/env python3
"""Her uygulama için arama motorunun okuyabileceği ayrı sayfa üretir, iki dilde:
habitom/ ve daysgo/ İngilizce (varsayılan), tr/habitom/ ve tr/daysgo/ Türkçe.

Tartio yayına girene kadar sitede yok. Geri eklemek için: META'ya tartio girdisi, ana sayfa
verisine (tools/data/apps.*.json) tartio ve legal/tartio-*.html (hepsi commit 9b04def'te duruyor).

Kısa metinler tools/data/apps.<dil>.json'dan (ana sayfayla ortak), ayrıntılı bölümler DETAIL'den gelir.
  python3 tools/build_uygulamalar.py
"""
import html, json, pathlib
from dil import DOMAIN, redirect_script, alternates, switch_link

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape

APP = {
    "habitom": dict(name="Habitom", store_id="6761863172", color="#3AB24C", on="#fff", category="HealthApplication",
                    legal=("habitom-privacy", "habitom-terms"), mail="habitro2026@gmail.com"),
    "daysgo": dict(name="DaysGo", store_id="6742336109", color="var(--ink)", on="var(--bg)", category="UtilitiesApplication",
                   legal=("daysgo-privacy", "daysgo-terms"), mail="support@serverdogan.com"),
}
# Arama sonucu için başlık ve açıklama
META = {
    "tr": {
        "habitom": dict(title="Habitom: alışkanlık takibi ve seri uygulaması (iPhone)",
                        desc="Habitom ile alışkanlıklarını her gün tek dokunuşla işaretle: görev, sayaç ve zamanlayıcı, seri takvimi, widget ve 100’den fazla hazır alışkanlık. Ücretsiz başla."),
        "daysgo": dict(title="DaysGo: geri sayım ve gün sayacı uygulaması (iPhone)",
                       desc="DaysGo bayrama, doğum gününe, sınava kalan günü saniyesine kadar sayar; geçen günü de tutar. Widget, Dinamik Ada ve Apple Watch. Ücretsiz başla."),
    },
    "en": {
        "habitom": dict(title="Habitom: habit tracker and streak app for iPhone",
                        desc="Check off your habits with one tap: tasks, counters and timers, streak calendars, widgets and 100+ ready-made habits. Free to start."),
        "daysgo": dict(title="DaysGo: countdown and day counter app for iPhone",
                       desc="DaysGo counts the days to a birthday, holiday or exam down to the second, and the days since too. Widgets, Dynamic Island and Apple Watch. Free to start."),
    },
}
# Arayüz metinleri
U = {
    "tr": dict(kicker="iPhone uygulaması", icon="simgesi", feature="Özellik", free="Ücretsiz", on_page="Bu sayfada",
               apps="Uygulamalar", privacy="Gizlilik", terms="Kullanım koşulları", support="Destek", tools="Gün hesaplama araçları",
               home="Beyusoft ana sayfa",
               trust="<b>Hesap yok, takip yok.</b> Girdiğin her şey iPhone’unda kalır. Bu sayfada reklam, analiz ve izleme aracı yoktur.",
               copy="© 2026 Beyusoft · Server Doğan. Apple, App Store, iPhone ve Apple Watch, Apple Inc.’in ticari markalarıdır.",
               tools_h="Ücretsiz gün hesaplama araçları", tools_p="Uygulamayı indirmeden hemen hesapla:", tools_dir="araclar",
               tools_list=[("iki-tarih-arasi-kac-gun", "İki tarih arası kaç gün", "Gün, hafta, ay ve iş günü"),
                           ("yilbasina-kac-gun-kaldi", "Yılbaşına kaç gün kaldı", "Saniye saniye canlı sayaç"),
                           ("bayrama-kac-gun-kaldi", "Bayrama kaç gün kaldı", "Ramazan ve Kurban Bayramı"),
                           ("dogum-gunume-kac-gun-var", "Doğum günüme kaç gün var", "Ve bugüne kadar kaç gün yaşadın")]),
    "en": dict(kicker="iPhone app", icon="icon", feature="Feature", free="Free", on_page="On this page",
               apps="Apps", privacy="Privacy", terms="Terms of use", support="Support", tools="Day counter tools",
               home="Beyusoft home",
               trust="<b>No account, no tracking.</b> Everything you enter stays on your iPhone. This page has no ads, analytics or tracking tools.",
               copy="© 2026 Beyusoft · Server Doğan. Apple, App Store, iPhone and Apple Watch are trademarks of Apple Inc.",
               tools_h="Free day counter tools", tools_p="Count right away, no download needed:", tools_dir="calculators",
               tools_list=[("days-between-dates", "Days between two dates", "Days, weeks, months and weekdays"),
                           ("days-until-new-year", "Days until New Year", "Live countdown to the second"),
                           ("days-until-eid", "Days until Eid", "Eid al-Fitr and Eid al-Adha"),
                           ("days-until-my-birthday", "Days until my birthday", "And how many days you have lived")]),
}
APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.37 12.6c-.02-2.2 1.8-3.26 1.88-3.31-1.02-1.5-2.62-1.7-3.19-1.72-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.19-1.54 2.67-.39 6.63 1.11 8.8.73 1.06 1.6 2.25 2.75 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.88.69 1.19-.02 1.94-1.08 2.67-2.14.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.31-.89-2.33-3.57zM14.18 6.13c.61-.74 1.02-1.76.91-2.78-.88.04-1.94.59-2.57 1.32-.56.65-1.06 1.69-.93 2.69.98.08 1.98-.5 2.59-1.23z"/></svg>'

# Uygulama sayfasına özel ayrıntılı bölümler. Ana sayfadaki kısa anlatımın yerine geçenler SKIP'te (simge adıyla).
# Kaynak: kod taraması (Habitom 0dd7eac, DaysGo 658f377) ve kasadaki Habitom envanteri.
SKIP = {"habitom": {"widget", "chart"}, "daysgo": {"island"}}
Y, N = "✓", "–"
DETAIL_TR = {
    "habitom": [
        dict(id="widgets", nav="Widget’lar", label="Ana ekran widget’ları · Pro",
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
        dict(id="live-activity", nav="Kilit ekranı", label="Kilit ekranı ve Dinamik Ada · ücretsiz",
             h="Süren alışkanlık kilit ekranında.",
             d="Zamanlayıcıyı başlatınca Canlı Etkinlik kendiliğinden açılır. Görev ve sayaç türündeki alışkanlıkları da detay ekranından Dinamik Ada’ya sabitleyebilirsin. Bu özellik ücretsiz sürümde de var.",
             items=[("Zamanlayıcı", "Kilit ekranında saniye saniye akan süre; geri sayımda son 60 saniye kırmızı. Duraklat, sürdür, sıfırla; süre dolunca “Tamamla”."),
                    ("Sayaç", "“4/8 bardak” gibi ilerleme ve − / ＋ düğmeleri. Telefonun kilidini açmadan bir bardak daha eklersin."),
                    ("Görev", "“Henüz yapılmadı” ya da “Tamamlandı ✓”; tek dokunuşla tamamla ya da geri al."),
                    ("Dinamik Ada", "Küçük halde ilerleme halkası ve süre; dokunup genişletince ad, durum, büyük değer, ilerleme çubuğu ve düğmeler."),
                    ("27 zamanlayıcı sesi", "Süre dolunca seçtiğin ses çalar; ileri sayımda hedefi aşabilirsin, sayaç durmaz.")],
             shots=[]),
        dict(id="statistics", nav="İstatistikler", label="İstatistikler · Pro",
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
        dict(id="achievements", nav="Başarılar", label="Başarılar ve puan",
             h="Her tamamlama puan, her seri rozet.",
             d="Her tamamlama 10 puan getirir; seri sürdükçe 50 puana kadar bonus eklenir. Yeni bir rozet açılınca konfeti patlar. Puanı ve rozeti ücretsiz sürümde de kazanırsın; rozet listesini ve toplam puanı görmek Pro ile.",
             items=[("21 rozet, dört grup", "6 seri, 3 hedef, 4 tamamlama ve 8 kupa rozeti. Kazanılmayanlar soluk ve kilitli durur, ne kadar puan getirdiği altında yazar."),
                    ("Seri rozetleri", "Haftalık Seri’den 100 Gün Seri’ye: 50, 100, 150, 250, 500 ve 1.000 puan."),
                    ("Kupalar", "Bronz, Gümüş ve Altın Kupa, Yıldız, Elmas, Taç, Roket ve Hedef."),
                    ("Son kazanılanlar", "Hangi rozeti hangi gün, hangi alışkanlıkla aldığın listede.")],
             shots=[("habitom-basarilar", "Seri ve kupa rozetleri; kilitliler soluk", 600, 1303, ""),
                    ("habitom-basarilar-koyu", "Başarılar ekranı, koyu tema", 600, 1304, "")]),
        dict(id="free-vs-pro", nav="Ücretsiz ve Pro", label="Ücretsiz ve Pro",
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
        dict(id="widgets", nav="Widget’lar", label="Widget’lar · Pro",
             h="Ana ekranda, kilit ekranında, saatte.",
             d="DaysGo’nun beş widget’ı var. Tek etkinlik gösteren widget’ı bir etkinliğe sabitleyebilir ya da “en yakın etkinlik” seçeneğiyle sırası geleni kendiliğinden göstermesini sağlayabilirsin.",
             items=[("Yaklaşan Etkinlik · küçük, orta", "Tek etkinlik, büyük sayıyla: kaç gün kaldığı ya da kaç gün geçtiği."),
                    ("Kilit ekranı · yuvarlak, dikdörtgen, satır", "Yuvarlakta kalan süre bir halka olarak dolar; dikdörtgende ad ve gün; satırda saatin üstünde tek cümle."),
                    ("Yaklaşan Etkinlikler listesi · orta, büyük", "Sıradaki etkinlikler: orta boyutta 3, büyükte 5."),
                    ("Son Eklenen Etkinlikler · orta, büyük", "En son eklediklerin, kalan günleriyle."),
                    ("Geçmiş etkinlikler · orta, büyük", "İki ayrı widget: üzerinden en çok gün geçenler (En Eski) ve en son geçenler (En Yeni). Bıraktığın sigaranın, evlilik yıl dönümünün sayacı burada.")],
             shots=[("daysgo-widget-tr", "Yaklaşan Etkinlikler ve Son Eklenen Etkinlikler widget’ları", 600, 1303, ""),
                    ("daysgo-ada-widget", "Dinamik Ada ilerleme çubuğuyla, altında widget’lar", 600, 1303, "")]),
        dict(id="live-activity", nav="Kilit ekranı", label="Canlı Etkinlik ve Dinamik Ada · Pro",
             h="Geri sayım kilit ekranında akar.",
             d="Bir etkinliği Canlı Etkinlik yapınca kalan süre kilit ekranında ve Dinamik Ada’da durur. İlerleme çubuğu güne doğru dolar; telefonun kilidini açmadan kaç gün kaldığını görürsün.",
             items=[],
             shots=[("daysgo-kilit-canli", "Kilit ekranında Ramazan Bayramı: 43 gün kaldı", 600, 1303, ""),
                    ("daysgo-ada-genis", "Dinamik Ada genişletilmiş görünüm", 600, 1303, "")]),
        dict(id="apple-watch", nav="Apple Watch", label="Apple Watch",
             h="Bileğinde de sayar.",
             d="Saat uygulaması etkinlik listeni gösterir. Kadran komplikasyonları yuvarlak, dikdörtgen, satır ve köşe biçiminde; sabitlediğin etkinliği ya da sıradakini gösterir.",
             items=[("Ücretsiz", "Saatte etkinlik listesi."), ("Pro", "Etkinlik detayı ve kadrana sabitleme.")], shots=[]),
        dict(id="events", nav="Etkinlik ve hatırlatıcı", label="Etkinlik, hatırlatıcı, görünüm",
             h="Her önemli gün için hazır bir tür.",
             d="Doğum günü, yıl dönümü, sınav, bayram, tatil, sigarayı bırakma gibi 43 hazır etkinlik türü var; her biri kendi simgesi ve rengiyle gelir. Tarihi bir kez girersin, gerisini DaysGo sayar.",
             items=[("Hatırlatıcılar", "1, 3, 6 ve 12 saat; 1 gün, 1 hafta ve 1 ay önce. Ayrıca kendi seçtiğin bir zaman ve her gün hatırlatma. “Varsayılan Hatırlatıcılar” her yeni etkinliğe kendiliğinden eklenir."),
                    ("Üç görünüm", "Liste, ızgara ve kaydırmalı kartlar. Etkinlik detayında gün, saat, dakika ve saniye ayrı ayrı."),
                                        ("PIN kilidi ve yedek", "Uygulamayı PIN ile kilitle; etkinliklerini yedekle, geri yükle, dışa aktar."),
                    ("22 dil", "Türkçe dahil 22 dilde kullanılabilir.")], shots=[]),
        dict(id="free-vs-pro", nav="Ücretsiz ve Pro", label="Ücretsiz ve Pro",
             h="Ücretsiz ne var, Pro ne katar?",
             d="Ücretsiz sürüm süresiz ve hesap istemez. Pro yıllık ya da ömür boyu tek ödeme.",
             table=[("Etkinlik sayısı", "1", "Sınırsız"),
                    ("Geri ve ileri sayım, saniye saniye", Y, Y),
                    ("43 hazır etkinlik türü", Y, Y),
                    ("Apple Watch", "Liste", "Liste, detay ve sabitleme"),
                    ("Gelişmiş bildirimler (özel, günlük, varsayılan)", N, Y),
                    ("Özel renk ve simge", N, Y),
                    ("Widget’lar", N, "Hepsi"),
                    ("Dinamik Ada ve kilit ekranı", N, Y),
                    ("PIN kilidi", N, Y),
                    ("Yedekleme, geri yükleme, dışa aktarma", N, Y)]),
    ],
}

DETAIL_EN = {
    "habitom": [
        dict(id="widgets", nav="Widgets", label="Home Screen widgets · Pro",
             h="Check it off without opening the app.",
             d="There are three widget families in six sizes. Pick a different habit for each widget, so water, reading and walking can sit side by side on one screen. The buttons on the widget work: tap and the entry is saved, the app stays closed.",
             items=[("Habit Calendar · small, medium, large", "The week or month of the habit you choose. View Mode is Automatic, Weekly or Monthly. The large size adds total, best streak and current streak under the month grid."),
                    ("Buttons on the widget", "✓ for a task, ＋ for a counter (it adds the step you used last), ▶ ⏸ ↺ for a timer. Tap a past day to check that day too."),
                    ("Yearly Calendar · medium, large", "A GitHub-style grid. The medium size shows the last 24 weeks, the large one the last 12 months. Partly done days are light, completed days are full color."),
                    ("Weekly Habits · medium", "The week of three habits, one under the other, each with a goal such as “Weekly: 2/4”. Tap the squares to complete."),
                    ("Look back", "A widget doesn’t have to show today: with Display Date it looks 1–4 weeks, 1–6 months or 1–2 years back.")],
             shots=[("habitom-widget-buyuk", "Large Habit Calendar in month view with the ＋ button", 677, 700, "plain"),
                    ("habitom-widget", "Medium Yearly Calendar and a weekly Habit Calendar", 600, 1304, ""),
                    ("habitom-widget-ayar", "Widget settings: habit, view mode, date", 600, 600, "plain")]),
        dict(id="live-activity", nav="Lock Screen", label="Lock Screen and Dynamic Island · free",
             h="The habit in progress, on the Lock Screen.",
             d="Start a timer and the Live Activity opens by itself. You can also pin task and counter habits to the Dynamic Island from their detail screen. This is part of the free version.",
             items=[("Timer", "The time runs second by second on the Lock Screen; in a countdown the last 60 seconds turn red. Pause, resume, reset; “Complete” when time is up."),
                    ("Counter", "Progress such as “4/8 glasses” with − and ＋ buttons. Add another glass without unlocking your phone."),
                    ("Task", "“Not done yet” or “Completed ✓”; complete or undo with one tap."),
                    ("Dynamic Island", "Compact: a progress ring and the time. Expanded: name, status, a big value, a progress bar and the buttons."),
                    ("27 timer sounds", "Your chosen sound plays when time is up; in count-up mode you can go past the goal and the timer keeps running.")],
             shots=[]),
        dict(id="statistics", nav="Statistics", label="Statistics · Pro",
             h="Which day slips, which week went well?",
             d="The statistics screen has six sections. Reorder them or hide the ones you don’t need. Each habit’s detail screen also has its own calendar and streak.",
             items=[("Summary", "Today, This Month, Active Streak and Total Days in four boxes."),
                    ("Weekly Performance", "Pick a week and see its seven days as bars, with the best day of the week and the change from the week before."),
                    ("Last 30 Days Trend", "One bar per day. Tap a day to open its list and see what was left undone."),
                    ("Yearly Activity Map", "The whole year in one grid, in seven shades, with the number of active days on top."),
                    ("Overall Performance", "Total completed and planned, your overall success rate and your most productive day."),
                    ("Comparison", "This week next to last week, this month next to last month, plus streak stats.")],
             shots=[("habitom-istat-ozet", "Summary and Weekly Performance", 600, 1303, ""),
                    ("habitom-istat-trend", "Last 30 Days Trend and Yearly Activity Map", 600, 1303, ""),
                    ("habitom-istat-genel", "Overall Performance and Comparison", 600, 1303, "")]),
        dict(id="achievements", nav="Achievements", label="Achievements and points",
             h="Every completion earns points, every streak a badge.",
             d="Each completion is worth 10 points, and a running streak adds a bonus of up to 50 points. Confetti pops when a new badge unlocks. You earn points and badges in the free version too; seeing the badge list and your total points is part of Pro.",
             items=[("21 badges in four groups", "6 streak, 3 goal, 4 completion and 8 trophy badges. Badges you haven’t earned stay faded and locked, with their points shown below."),
                    ("Streak badges", "From Weekly Streak to Century Streak: 50, 100, 150, 250, 500 and 1,000 points."),
                    ("Trophies", "Bronze, Silver and Gold Trophy, Star, Diamond, Crown, Rocket and Target."),
                    ("Recently earned", "A list of which badge you earned on which day, with which habit.")],
             shots=[("habitom-basarilar", "Streak and trophy badges; locked ones are faded", 600, 1303, ""),
                    ("habitom-basarilar-koyu", "Achievements screen in dark mode", 600, 1304, "")]),
        dict(id="free-vs-pro", nav="Free and Pro", label="Free and Pro",
             h="What’s free, what does Pro add?",
             d="The free version has no time limit and needs no account. Pro is yearly (7-day free trial), monthly or a one-time lifetime purchase.",
             table=[("Active habits", "3", "Unlimited"),
                    ("Task, counter and timer", Y, Y),
                    ("Streaks, week / month / year calendars", Y, Y),
                    ("110 ready-made habit templates", Y, Y),
                    ("Lock Screen and Dynamic Island", Y, Y),
                    ("Morning, noon, evening and end-of-day notifications", Y, Y),
                    ("Earning points and badges", Y, Y),
                    ("Home Screen widgets", N, Y),
                    ("Detailed statistics", N, Y),
                    ("Badge list and total points", N, Y),
                    ("Weekly, monthly, yearly day goals; total amount goals", N, Y),
                    ("Per-habit reminders", N, Y),
                    ("Archive, backup and export", N, Y),
                    ("Theme, app and background colors", N, Y)]),
    ],
    "daysgo": [
        dict(id="widgets", nav="Widgets", label="Widgets · Pro",
             h="On the Home Screen, the Lock Screen and your watch.",
             d="DaysGo has five widgets. Pin a single-event widget to one event, or choose “nearest event” so it always shows whatever comes next.",
             items=[("Upcoming Event · small, medium", "One event with a big number: days left or days since."),
                    ("Lock Screen · circular, rectangular, inline", "The circle fills as time runs out; the rectangle shows name and days; the inline one is a single line above the clock."),
                    ("Upcoming Events list · medium, large", "What comes next: 3 events in medium, 5 in large."),
                    ("Latest Added Events · medium, large", "The events you added most recently, with days left."),
                    ("Past Events · medium, large", "Two widgets: the events furthest behind you (Oldest) and the most recent ones (Newest). The counter for the day you quit smoking or your wedding anniversary lives here.")],
             shots=[("daysgo-widget-tr", "Upcoming Events and Latest Added Events widgets", 600, 1303, ""),
                    ("daysgo-ada-widget", "Dynamic Island with a progress bar, widgets below", 600, 1303, "")]),
        dict(id="live-activity", nav="Lock Screen", label="Live Activity and Dynamic Island · Pro",
             h="The countdown runs on the Lock Screen.",
             d="Turn an event into a Live Activity and the time left stays on the Lock Screen and in the Dynamic Island. The progress bar fills toward the day, so you see how long is left without unlocking your phone.",
             items=[],
             shots=[("daysgo-kilit-canli", "Live Activity on the Lock Screen with days left", 600, 1303, ""),
                    ("daysgo-ada-genis", "Expanded Dynamic Island", 600, 1303, "")]),
        dict(id="apple-watch", nav="Apple Watch", label="Apple Watch",
             h="It counts on your wrist too.",
             d="The watch app shows your event list. Watch face complications come in circular, rectangular, inline and corner styles and show your pinned event or the next one.",
             items=[("Free", "Event list on the watch."), ("Pro", "Event details and pinning to the watch face.")], shots=[]),
        dict(id="events", nav="Events and reminders", label="Events, reminders, views",
             h="A ready-made type for every big day.",
             d="There are 43 ready-made event types such as birthday, anniversary, exam, holiday, vacation and quitting smoking, each with its own icon and color. Enter the date once and DaysGo does the counting.",
             items=[("Reminders", "1, 3, 6 and 12 hours; 1 day, 1 week and 1 month before. Also a time of your own and a daily reminder. “Default Reminders” are added to every new event automatically."),
                    ("Three views", "List, grid and swipeable cards. The event detail shows days, hours, minutes and seconds separately."),
                    ("PIN lock and backup", "Lock the app with a PIN; back up, restore and export your events."),
                    ("22 languages", "Available in 22 languages, including English and Turkish.")], shots=[]),
        dict(id="free-vs-pro", nav="Free and Pro", label="Free and Pro",
             h="What’s free, what does Pro add?",
             d="The free version has no time limit and needs no account. Pro is yearly or a one-time lifetime purchase.",
             table=[("Number of events", "1", "Unlimited"),
                    ("Count down and up, second by second", Y, Y),
                    ("43 ready-made event types", Y, Y),
                    ("Apple Watch", "List", "List, details and pinning"),
                    ("Advanced notifications (custom, daily, default)", N, Y),
                    ("Custom color and icon", N, Y),
                    ("Widgets", N, "All"),
                    ("Dynamic Island and Lock Screen", N, Y),
                    ("PIN lock", N, Y),
                    ("Backup, restore, export", N, Y)]),
    ],
}


DETAIL = {"tr": DETAIL_TR, "en": DETAIL_EN}


def detail_html(blocks, pic, u):
    out = []
    for b in blocks:
        body = ""
        if b.get("items"):
            body += '<div class="specs">' + "".join(f"<article><h3>{e(t)}</h3><p>{e(x)}</p></article>" for t, x in b["items"]) + "</div>"
        if b.get("table"):
            rows = "".join(f"<tr><th scope=\"row\">{e(r[0])}</th><td>{e(r[1])}</td><td>{e(r[2])}</td></tr>" for r in b["table"])
            body += f'<div class="tbl"><table><thead><tr><th scope="col">{u["feature"]}</th><th scope="col">{u["free"]}</th><th scope="col">Pro</th></tr></thead><tbody>{rows}</tbody></table></div>'
        if b.get("shots"):
            figs = "".join(f'<figure class="{s[4]}">{pic(s)}<figcaption>{e(s[1])}</figcaption></figure>' for s in b["shots"])
            body += f'<div class="dpics n{len(b["shots"])}">{figs}</div>'
        out.append(f'<section class="detail" id="{b["id"]}"><p class="label">{e(b["label"])}</p><h2>{e(b["h"])}</h2><p class="lead">{e(b["d"])}</p>{body}</section>')
    jump = f'<nav class="jump" aria-label="{u["on_page"]}">' + "".join(f'<a href="#{b["id"]}">{e(b["nav"])}</a>' for b in blocks) + "</nav>"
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
CSS += """
.app-top .lang{margin-left:auto;font-size:15px;font-weight:600;text-decoration:none;color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:6px 12px}
.app-top .switch{order:3;width:100%}
@media (min-width:640px){.app-top .switch{order:0;width:auto}}
"""


def page(key, lang, a, icons):
    m, mm, u = APP[key], META[lang][key], U[lang]
    P = "../" if lang == "en" else "../../"
    en_url, tr_url = f"{DOMAIN}/{key}/", f"{DOMAIN}/tr/{key}/"
    url = en_url if lang == "en" else tr_url
    SH = ROOT / "assets" / "shots"

    def shot(name):
        return name + "-en" if lang == "en" and (SH / f"{name}-en.jpg").exists() else name

    def pic(s, lazy=True):
        w = s[2] if len(s) > 3 and isinstance(s[2], int) else 600
        h = s[3] if len(s) > 3 and isinstance(s[3], int) else 1304
        return (f'<img src="{P}assets/shots/{shot(s[0])}.jpg" width="{w}" height="{h}" alt="{e(s[1])}"'
                + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '>')

    store = f"https://apps.apple.com/{'tr/' if lang == 'tr' else ''}app/id{m['store_id']}"
    hero_shot = a["f"][0]["s"][0]
    cta = f'<a class="btn" href="{store}?ct=site-{key}{"" if lang == "tr" else "-en"}">{APPLE}{e(a["cta"])}</a>'
    feats = []
    for i, f in enumerate(a["f"]):
        if f["i"] in SKIP.get(key, ()):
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
        f'<a href="../{k}/"{" aria-current=\"page\"" if k == key else ""}><img src="{P}assets/{k}-icon.png" alt="">{APP[k]["name"]}</a>'
        for k in APP)
    jump, details = detail_html(DETAIL[lang].get(key, []), pic, u)
    tdir = P + u["tools_dir"] + "/"
    extra = ""
    if key == "daysgo":
        extra = (f'<h2>{u["tools_h"]}</h2><p>{u["tools_p"]}</p>\n<div class="more">'
                 + "".join(f'<a href="{tdir}{slug}.html">{e(t)}<span>{e(d)}</span></a>' for slug, t, d in u["tools_list"]) + "</div>")
    ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": m["name"], "description": mm["desc"],
          "operatingSystem": "iOS", "applicationCategory": m["category"], "inLanguage": lang, "url": url,
          "image": f"{DOMAIN}/assets/{key}-icon.png", "author": {"@type": "Organization", "name": "Beyusoft"},
          "installUrl": store, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY" if lang == "tr" else "USD"}}
    legal = "".join(f'<a href="{P}legal/{p}.html">{t}</a>' for p, t in zip(m["legal"], (u["privacy"], u["terms"])))
    other_rel = f"../tr/{key}/" if lang == "en" else f"../../{key}/"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(mm["title"])}</title>
<meta name="description" content="{e(mm["desc"])}">
<link rel="canonical" href="{url}">
{alternates(en_url, tr_url)}
{redirect_script(lang, other_rel)}<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(mm["title"])}">
<meta property="og:description" content="{e(mm["desc"])}">
<meta property="og:image" content="{DOMAIN}/assets/shots/{shot(hero_shot[0])}.jpg">
<meta property="og:locale" content="{'tr_TR' if lang == 'tr' else 'en_US'}">
<meta property="og:site_name" content="Beyusoft">
<meta name="apple-itunes-app" content="app-id={m["store_id"]}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{P}assets/{key}-icon.png">
<link rel="apple-touch-icon" href="{P}assets/{key}-icon.png">
<link rel="stylesheet" href="{P}araclar/arac.css">
<style>:root{{--app:{m["color"]};--on:{m["on"]};--app-icon:{m["color"] if key != "daysgo" else "var(--ink)"}}}{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div class="wrap">
<header class="app-top">
  <a class="brand" href="../">Beyusoft</a>
  <nav class="switch" aria-label="{u["apps"]}">{switch}</nav>
  {switch_link(lang, other_rel)}
</header>
<main>
<section class="hero">
  <div>
    <img class="icon" src="{P}assets/{key}-icon.png" width="84" height="84" alt="{m['name']} {u['icon']}">
    <p class="kicker">{m['name']} · {u['kicker']}</p>
    <h1>{e(a["title"])}</h1>
    <p class="lead">{e(a["lede"])}</p>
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
  <nav><a href="../">{u["home"]}</a>{legal}<a href="{P}legal/support.html">{u["support"]}</a><a href="{tdir}">{u["tools"]}</a><a href="mailto:{m["mail"]}">{m["mail"]}</a></nav>
  <p>{u["trust"]}</p>
  <p>{u["copy"]}</p>
</footer>
</div>
</body>
</html>
"""


def main():
    icons = json.loads((ROOT / "tools" / "data" / "icons.json").read_text(encoding="utf-8"))
    done = []
    for lang in ("en", "tr"):
        apps = json.loads((ROOT / "tools" / "data" / f"apps.{lang}.json").read_text(encoding="utf-8"))
        for key in APP:
            out = ROOT / (key if lang == "en" else f"tr/{key}")
            out.mkdir(parents=True, exist_ok=True)
            (out / "index.html").write_text(page(key, lang, apps[key], icons), encoding="utf-8")
            done.append(str((out / "index.html").relative_to(ROOT)))
    print("yazıldı:", ", ".join(done))


if __name__ == "__main__":
    main()
