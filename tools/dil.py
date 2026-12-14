"""Site dilleri: İngilizce varsayılan (kök adres), Türkçe /tr/ altında.

Ziyaretçi ilk kez bir İngilizce sayfaya gelirse ve saat dilimi Türkiye ya da tarayıcı dili Türkçe
ise aynı sayfanın Türkçesine gider. Dil düğmesine basınca seçim localStorage 'dil' anahtarına
yazılır; o andan sonra otomatik yönlendirme yerine bu seçim geçerlidir. Arama motoru botları
yönlendirilmez; iki dil hreflang etiketleriyle birbirine bağlıdır.
"""
import html

DOMAIN = "https://omegafi.github.io/beyusoft"
BOTS = r"bot|crawl|spider|slurp|lighthouse|facebookexternalhit|preview"


def redirect_script(lang, other_url):
    """Sayfanın <head>'ine konur. lang: bu sayfanın dili; other_url: öbür dilin adresi."""
    if lang == "en":
        body = (f"var d;try{{d=localStorage.getItem('dil')}}catch(e){{}}"
                f"if(!d){{if(/{BOTS}/i.test(navigator.userAgent))return;"
                "var z='';try{z=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}"
                "var l=((navigator.languages&&navigator.languages[0])||navigator.language||'').toLowerCase();"
                "d=(z==='Europe/Istanbul'||z==='Asia/Istanbul'||l.slice(0,2)==='tr')?'tr':'en'}"
                f"if(d==='tr')location.replace('{other_url}'+location.hash)")
    else:
        # Türkçe sayfa: yalnız açıkça İngilizce seçmiş ziyaretçiyi geri gönderir
        body = ("var d;try{d=localStorage.getItem('dil')}catch(e){}"
                f"if(d==='en'&&!/{BOTS}/i.test(navigator.userAgent))location.replace('{other_url}'+location.hash)")
    return ("<script>\n// Dil seçimi: Türkiye'den (ya da Türkçe tarayıcıyla) gelen Türkçe sayfayı görür, diğerleri İngilizce.\n"
            f"(function(){{{body}}})();\n</script>\n")


def alternates(en_url, tr_url):
    return (f'<link rel="alternate" hreflang="en" href="{en_url}">\n'
            f'<link rel="alternate" hreflang="tr" href="{tr_url}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{en_url}">')


def switch_link(lang, other_rel, cls="lang"):
    """Öbür dile geçiş bağlantısı; tıklanınca seçim kaydedilir."""
    other = "tr" if lang == "en" else "en"
    label = "Türkçe" if other == "tr" else "English"
    return (f'<a class="{cls}" href="{html.escape(other_rel)}" hreflang="{other}" lang="{other}" '
            f'onclick="try{{localStorage.setItem(\'dil\',\'{other}\')}}catch(e){{}}">{label}</a>')
