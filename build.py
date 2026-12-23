#!/usr/bin/env python3
"""Uygulamaların gizlilik, destek ve kullanım koşulları sayfalarını üretir: python3 -I build.py → docs/

site.json: publisher (App Store'daki satıcı adı), email (herkese açık destek adresi), base_url.
Boş alan varsa sayfalar üretilir ama "DOLDURULACAK" yazar ve betik 1 ile çıkar: o haliyle yayınlanmaz.
Metinlerin başlık yapısı General Legal şablonlarından (CC0) alındı; içerik uygulamaların gerçek davranışına göre yazıldı.
"""
import html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
CFG = json.loads((ROOT / "site.json").read_text())
OUT = ROOT / "docs"
MISSING = [k for k in ("publisher", "email", "base_url") if not CFG[k]]
PUB = CFG["publisher"] or "DOLDURULACAK (yayıncı adı)"
MAIL = CFG["email"] or "DOLDURULACAK (e-posta)"
Y, M, D = CFG["updated"].split("-")
MONTHS_TR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
MONTHS_EN = "January February March April May June July August September October November December".split()
DATE = {"tr": f"{int(D)} {MONTHS_TR[int(M)-1]} {Y}", "en": f"{MONTHS_EN[int(M)-1]} {int(D)}, {Y}"}
EULA = "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"

APPS = json.loads((ROOT / "apps.json").read_text())

T = {
    "tr": dict(privacy="Gizlilik Politikası", support="Destek", terms="Kullanım Koşulları", updated="Son güncelleme",
               contact="İletişim", other="English", home="Uygulamalar"),
    "en": dict(privacy="Privacy Policy", support="Support", terms="Terms of Use", updated="Last updated",
               contact="Contact", other="Türkçe", home="Apps"),
}

CSS = """:root{color-scheme:light dark}body{font:17px/1.6 -apple-system,system-ui,sans-serif;max-width:42rem;margin:0 auto;
padding:1.5rem 1.1rem 4rem}h1{font-size:1.8rem;line-height:1.2;margin:.8rem 0 .2rem}h2{font-size:1.15rem;margin:1.8rem 0 .3rem}
p{margin:.5rem 0}nav{display:flex;flex-wrap:wrap;gap:.4rem 1rem;font-size:.95rem}.muted{opacity:.7;font-size:.95rem}
a{color:#0a63c9}@media(prefers-color-scheme:dark){a{color:#7ab8ff}}ul{padding-left:1.2rem}"""


def common_privacy(lang, app):
    name = app["name"]
    if lang == "tr":
        return [
            ("Apple'ın sağladığı veriler", [
                "Uygulamayı Apple'ın App Store'undan indirirsin; indirme ve hesap bilgilerini Apple kendi politikasına göre işler. "
                "Telefonunda analizleri geliştiricilerle paylaşmayı açtıysan Apple bize toplu istatistik ve çökme raporu gösterebilir. "
                "Bunlardan kim olduğunu anlayamayız. Bu paylaşımı Ayarlar → Gizlilik ve Güvenlik → Analizler ve İyileştirmeler bölümünden kapatabilirsin."]),
            ("Bize yazarsan", [
                "Destek için e-posta gönderirsen adını (yazdıysan), e-posta adresini ve mesajını yalnız sana cevap vermek için kullanırız. "
                "Hukuki dayanak, talebini yanıtlamaktaki meşru menfaattir (KVKK m. 5/2-f, GDPR m. 6/1-f). Bilgiyi satmayız ve pazarlama için "
                "kullanmayız; e-posta hizmeti sağlayıcımız mesajı bizim adımıza saklar ve sunucuları yurt dışında olabilir. "
                "Talebin sonuçlanınca yazışmayı sileriz. Göndermek istemediğin bilgiyi, özellikle sağlık bilgisini, yazma."]),
            ("Bu web sayfası", [
                "Bu sayfada çerez, analiz ya da reklam yoktur. Sayfayı GitHub Pages barındırır; GitHub, güvenlik için ziyaretçinin IP adresini "
                "kendi politikasına göre kaydedebilir."]),
            ("Haklarındaki kontrol sende", [
                f"{name} içindeki verilere biz erişemeyiz; onları uygulamadan kendin görür, düzeltir ve silersin. Bize gönderdiğin e-postalar için "
                "KVKK'nın 11. maddesindeki ve GDPR'ın 15–21. maddelerindeki haklarını (erişim, düzeltme, silme, işlemeye itiraz ve diğerleri) "
                "aşağıdaki adrese yazarak kullanabilirsin. En geç 30 gün içinde cevap veririz. Cevabımızı yeterli bulmazsan Kişisel Verileri "
                "Koruma Kurulu'na ya da yaşadığın ülkenin veri koruma kurumuna şikâyette bulunabilirsin."]),
        ]
    return [
        ("Data Apple provides", [
            "You download the app from Apple's App Store; Apple processes download and account information under its own policy. If you chose to "
            "share analytics with developers on your device, Apple may show us aggregated statistics and crash reports. We cannot tell who you are "
            "from them. You can turn this off in Settings → Privacy & Security → Analytics & Improvements."]),
        ("If you contact us", [
            "If you email us for support, we use your name (if you give it), your email address and your message only to reply to you. The legal basis "
            "is our legitimate interest in answering your request (GDPR Art. 6(1)(f); Turkish KVKK Art. 5/2-f). We do not sell this information or use "
            "it for marketing; our email provider stores the message on our behalf and its servers may be in another country. We delete the "
            "correspondence once your request is resolved. Please don't send information you'd rather not share, especially health information."]),
        ("This web page", [
            "This page has no cookies, analytics or ads. It is hosted on GitHub Pages; GitHub may log visitors' IP addresses for security under its own policy."]),
        ("You are in control", [
            f"We cannot access the data inside {name}; you view, correct and delete it yourself in the app. For emails you have sent us, you can exercise your "
            "rights under GDPR Articles 15–21, Turkish KVKK Article 11 and applicable US state laws (access, correction, deletion, objection and others) by "
            "writing to the address below. We reply within 30 days. If you are not satisfied, you can complain to your local data protection authority. "
            "We do not sell or share personal information."]),
    ]


def esc(s):
    return html.escape(s, quote=False)


def section(title, paras):
    out = [f"<h2>{esc(title)}</h2>"]
    for p in paras:
        if isinstance(p, list):
            out.append("<ul>" + "".join(f"<li>{esc(i)}</li>" for i in p) + "</ul>")
        else:
            out.append(f"<p>{esc(p)}</p>")
    return "\n".join(out)


def contact(lang):
    who = {"tr": "Yayıncı ve veri sorumlusu", "en": "Publisher and data controller"}[lang]
    return f'<h2>{T[lang]["contact"]}</h2>\n<p>{who}: {esc(PUB)}<br><a href="mailto:{esc(MAIL)}">{esc(MAIL)}</a></p>'


def page(lang, app, kind, body):
    t = T[lang]
    o = "en" if lang == "tr" else "tr"
    title = f'{app["name"]}: {t[kind]}'
    nav = " ".join(f'<a href="{k}.html">{t[k]}</a>' for k in ("privacy", "support", "terms") if k != kind)
    return (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{CSS}</style></head><body>\n'
            f'<nav><a href="../../index.html">{t["home"]}</a> {nav} <a href="../{o}/{kind}.html" hreflang="{o}">{t["other"]}</a></nav>\n'
            f'<h1>{esc(title)}</h1>\n<p class="muted">{t["updated"]}: {DATE[lang]}</p>\n{body}\n</body></html>\n')


def build():
    for slug, app in APPS.items():
        for lang in ("tr", "en"):
            c = app[lang]
            d = OUT / slug / lang
            d.mkdir(parents=True, exist_ok=True)
            changes = {"tr": ("Değişiklikler", ["Bu politika değişirse yeni hali bu sayfada ve uygulamada, yeni tarihiyle yayınlanır."]),
                       "en": ("Changes", ["If this policy changes, the new version is published on this page and in the app with a new date."])}[lang]
            body = "\n".join(section(*s) for s in c["privacy"] + common_privacy(lang, app) + [changes]) + "\n" + contact(lang)
            (d / "privacy.html").write_text(page(lang, app, "privacy", body))
            (d / "support.html").write_text(page(lang, app, "support", "\n".join(section(*s) for s in c["support"]) + "\n" + contact(lang)))
            lic = {"tr": f'<h2>Lisans</h2><p>{esc(app["name"])} uygulamasını kullanımın, Apple\'ın <a href="{EULA}">Standart Son Kullanıcı Lisans Sözleşmesi</a>\'ne tabidir. '
                         'Uygulama ücretsizdir; hesap, abonelik ve uygulama içi satın alma yoktur.</p>',
                   "en": f'<h2>License</h2><p>Your use of {esc(app["name"])} is governed by Apple\'s <a href="{EULA}">Standard End User License Agreement</a>. '
                         'The app is free, with no account, subscription or in-app purchase.</p>'}[lang]
            law = {"tr": ("Tüketici haklarının korunması", ["Bu sayfadaki hiçbir ifade, yaşadığın ülkenin yasalarının tanıdığı ve sözleşmeyle kaldırılamayan tüketici haklarını sınırlamaz."]),
                   "en": ("Your consumer rights", ["Nothing on this page limits consumer rights under your local law that cannot be waived by contract."])}[lang]
            (d / "terms.html").write_text(page(lang, app, "terms", lic + "\n" + "\n".join(section(*s) for s in c["terms"] + [law]) + "\n" + contact(lang)))
    links = "\n".join(
        f'<h2>{esc(a["name"])}</h2>\n<p>{esc(a["tr"]["tagline"])}<br><span class="muted" lang="en">{esc(a["en"]["tagline"])}</span></p>\n<nav>'
        + " ".join(f'<a href="{s}/{l}/{k}.html" hreflang="{l}">{T[l][k]}</a>' for l in ("tr", "en") for k in ("privacy", "support", "terms")) + "</nav>"
        for s, a in APPS.items())
    (OUT / "index.html").write_text(
        f'<!doctype html>\n<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>Uygulamalar</title><style>{CSS}</style></head><body>\n<h1>Uygulamalar</h1>\n{links}\n</body></html>\n')
    (OUT / ".nojekyll").write_text("")


build()
print("Üretildi:", sum(1 for _ in OUT.rglob("*.html")), "sayfa")
if MISSING:
    print("EKSİK, yayınlama:", ", ".join(MISSING))
    sys.exit(1)
