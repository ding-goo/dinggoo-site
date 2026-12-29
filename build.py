"""DING GOO's public pages for GitHub Pages:  python3 build.py

  source/privacy-policy.ar.md + .en.md → privacy/index.html   (the app opens https://dinggoo.app/privacy)
  source/terms.ar.md + .en.md          → terms/index.html
  (written here, Arabic + English)     → support/index.html, index.html
  English pages (1.3; the app in English opens them; the Arabic text prevails), one folder per page:
  source/privacy-policy.en.md → en/privacy/index.html, source/terms.en.md → en/terms/index.html,
  en/support/index.html, en/index.html. Each page links to the same page in the other language.
  (written here, Arabic only)          → tiktok/index.html, tiktok-ad/index.html: App Store download pages

The texts are the approved ones, copied from the app project (docs/privacy/, 26 November 2026); the English is a
translation of the Arabic, and the Arabic prevails. Edit the texts in source/, never the HTML, then run this again. Plain static files: no scripts (but the
TikTok card on the download pages), no
analytics, no outside fonts (Tajawal is hosted here, under its OFL licence in fonts/). Contact: support@dinggoo.app.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "source"
DOMAIN = "dinggoo.app"
EMAIL = "support@dinggoo.app"

# DING GOO's colours (design/tokens.json in the app project), light and dark
CSS = """
@font-face{font-family:"Tajawal";src:url("/fonts/Tajawal-Regular.ttf") format("truetype");font-weight:400;font-display:swap}
@font-face{font-family:"Tajawal";src:url("/fonts/Tajawal-Bold.ttf") format("truetype");font-weight:700;font-display:swap}
:root{--bg:#FCFAF7;--card:#FFFFFF;--ink:#1E1B3A;--muted:#6B6785;--line:#ECE8F3;--accent:#6346E8;--tint:#EFEBFF;--on-accent:#FFFFFF}
@media (prefers-color-scheme:dark){:root{--bg:#15131F;--card:#1F1C2E;--ink:#F3F1FA;--muted:#A9A5C0;--line:#34304A;--accent:#9C88FF;--tint:#2E2752;--on-accent:#15131F}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.8 "Tajawal",-apple-system,"SF Arabic","Geeza Pro","Segoe UI",Tahoma,sans-serif}
main{max-width:760px;margin:0 auto;padding:24px 16px 48px}
.top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:8px}
.brand{color:var(--accent);font-weight:700;letter-spacing:.5px;text-decoration:none;font-size:18px}
.lang{display:inline-block;padding:6px 14px;border-radius:999px;background:var(--tint);color:var(--accent);font-weight:700;font-size:15px;text-decoration:none}
article{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:20px 20px 8px;margin:16px 0}
h1{font-size:26px;line-height:1.4;margin:4px 0 8px}
h2{font-size:19px;line-height:1.5;margin:28px 0 6px;color:var(--accent)}
p,li{color:var(--ink);overflow-wrap:anywhere}
.meta{color:var(--muted);font-size:15px}
ul{padding-inline-start:22px;margin:6px 0}
li{margin:6px 0}
a{color:var(--accent)}
.hero{text-align:center;padding:32px 20px}
.hero h1{font-size:34px;margin:0 0 6px;color:var(--accent);letter-spacing:1px}
.hero p{margin:4px 0;font-size:18px}
.links{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:20px}
.links a{display:inline-block;padding:10px 20px;border-radius:999px;background:var(--accent);color:var(--on-accent);font-weight:700;text-decoration:none}
footer{margin-top:32px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:15px;text-align:center}
footer a{margin:0 8px}
"""


def inline(text: str) -> str:
    """Escapes, then links only our own addresses: the support email and pages of dinggoo.app."""
    out = html.escape(text, quote=False)
    out = re.sub(rf"https://{re.escape(DOMAIN)}(/[a-z/]*[a-z])?", lambda m: f'<a href="{m.group(1) or "/"}">{m.group(0)}</a>', out)
    return out.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')


META = ("آخر تحديث:", "مقدّم الخدمة:", "للتواصل:", "Last updated:", "Service provider:", "Contact:")


def body_of(text: str) -> tuple[str, str]:
    """Plain lines: a title, then blocks separated by blank lines. A short line alone is a heading, "- " lines are a
    list, «1. الخدمة» / "1. The service" starts a numbered heading with its paragraph under it."""
    lines = text.strip().splitlines()
    title, blocks, cur = lines[0].strip(), [], []
    for line in lines[1:] + [""]:
        if line.strip():
            cur.append(line.strip())
        elif cur:
            blocks.append(cur)
            cur = []
    parts = []
    for b in blocks:
        if any(l.startswith(META) for l in b):
            parts.append('<p class="meta">' + "<br>".join(inline(l) for l in b) + "</p>")
            continue
        if re.match(r"^\d+\. \S", b[0]):
            parts.append(f"<h2>{inline(b[0])}</h2>")
            b = b[1:]
        elif len(b) == 1 and not b[0].startswith("- ") and len(b[0]) < 60 and not b[0].endswith((".", ":", "؟", "?")):
            parts.append(f"<h2>{inline(b[0])}</h2>")
            continue
        items = [l for l in b if l.startswith("- ")]
        if items:
            parts.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in items) + "</ul>")
        parts += [f"<p>{inline(l)}</p>" for l in b if not l.startswith("- ")]
    return title, "\n".join(parts)


def article(text: str, lang: str) -> tuple[str, str]:
    title, body = body_of(text)
    direction = "rtl" if lang == "ar" else "ltr"
    return title, f'<article id="{lang}" lang="{lang}" dir="{direction}">\n<h1>{html.escape(title)}</h1>\n{body}\n</article>'


def other(path: str) -> str:
    """The same page in the other language: /privacy ↔ /en/privacy/, / ↔ /en/."""
    if path.startswith("/en"):
        return (path[3:].rstrip("/") + "/") if path[3:].strip("/") else "/"
    return "/en" + (path.rstrip("/") + "/" if path != "/" else "/")


def footer(lang: str) -> str:
    if lang == "en":
        return ('<footer><a href="/en/privacy/">Privacy</a><a href="/en/terms/">Terms</a>'
                f'<a href="/en/support/">Support</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></footer>')
    return ('<footer><a href="/privacy/">الخصوصية</a><a href="/terms/">الشروط</a>'
            f'<a href="/support/">الدعم</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></footer>')


def page(title: str, path: str, content: str, lang: str = "ar") -> str:
    en = lang == "en"
    switch = (f'<a class="lang" href="{other(path)}" lang="ar" dir="rtl">العربية</a>' if en else
              f'<a class="lang" href="{other(path)}" lang="en">English</a>')
    return f"""<!doctype html>
<html lang="{lang}" dir="{"ltr" if en else "rtl"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<title>{html.escape(title)}</title>
<link rel="canonical" href="https://{DOMAIN}{path}">
<style>{CSS}</style>
</head>
<body>
<main>
<div class="top"><a class="brand" href="{"/en/" if en else "/"}">DING GOO</a>{switch}</div>
{content}
{footer(lang)}
</main>
</body>
</html>
"""


def legal(name: str, path: str, lang: str) -> str:
    title, body = article((SRC / f"{name}.{lang}.md").read_text(encoding="utf-8"), lang)
    return page(title, path, body, lang)


SUPPORT_AR = f"""دعم دينغ غو (DING GOO)

للتواصل: {EMAIL}

اكتب لنا من البريد المسجّل في حسابك، ولا ترسل صور أطفالك أو رسائل المدرسة كاملة.


حذف الحساب

- من التطبيق: «حسابي» ← «الملف الشخصي» ← «حذف الحساب وجميع البيانات». تُلغى كل الجلسات فوراً، وتُمحى بيانات العائلة خلال ساعة.
- لا تحتاج مراسلتنا لذلك. وإن لم تستطع الدخول، راسلنا من بريدك المسجّل.


الاشتراك

- الإدارة والإلغاء: من «إدارة الاشتراك» في التطبيق، أو من إعدادات Apple ID على جهازك.
- اشتريت ولم يظهر الاشتراك: «استعادة المشتريات» في شاشة الاشتراك.
- الاسترداد: تتولاه Apple وفق سياساتها.


جهاز الطفل

- من جهاز ولي الأمر: «ربط جهاز» للطفل، ثم امسح رمز QR بجهاز الطفل، أو افتح عليه رابط الربط.
- يصلك تنبيه كلما رُبط جهاز جديد بحساب طفلك. ويمكنك إلغاء ربط أي جهاز في أي وقت.


روابط

- سياسة الخصوصية: https://{DOMAIN}/privacy
- شروط الاستخدام: https://{DOMAIN}/terms
"""

SUPPORT_EN = f"""DING GOO support

Contact: {EMAIL}

Write to us from the email address on your account, and please don't send photos of your children or whole school messages.


Deleting your account

- In the app: ‘Account’ → ‘Profile’ → ‘Delete account and all data’. All sessions end at once, and the family's data is erased within an hour.
- You don't need to write to us for that. If you can't sign in, write to us from your registered email.


Subscription

- Manage or cancel: ‘Manage subscription’ in the app, or your Apple ID settings on your device.
- You paid and the subscription doesn't show: ‘Restore purchases’ on the subscription screen.
- Refunds: handled by Apple under its own policies.


Your child's device

- On the parent's device: ‘Link a device’ for the child, then scan the QR code with the child's device, or open the link on it.
- You get a notification whenever a new device is linked to your child. You can unlink any device at any time.


Links

- Privacy Policy: https://{DOMAIN}/en/privacy
- Terms of Use: https://{DOMAIN}/en/terms
"""


def index(lang: str = "ar") -> str:
    if lang == "en":
        content = """<article class="hero" lang="en" dir="ltr">
<h1>DING GOO</h1>
<p>Turns school messages into organised tasks for each child, on iPhone and iPad.</p>
<div class="links">
<a href="/en/privacy/">Privacy Policy</a>
<a href="/en/terms/">Terms of Use</a>
<a href="/en/support/">Support</a>
</div>
</article>"""
        return page("DING GOO", "/en/", content, "en")
    content = """<article class="hero" lang="ar" dir="rtl">
<h1>DING GOO</h1>
<p>يحوّل رسائل المدرسة إلى مهام منظّمة لكل طفل، على iPhone و iPad.</p>
<div class="links">
<a href="/privacy/">سياسة الخصوصية</a>
<a href="/terms/">شروط الاستخدام</a>
<a href="/support/">الدعم</a>
</div>
</article>"""
    return page("DING GOO — دينغ غو", "/", content)


# Download pages for TikTok: the link in bio and the ad. One App Store campaign each (ct=), so App Store Connect
# counts them apart. A plain link, no redirect: TikTok's in-app browser may not open the store by itself.
STORE = "https://apps.apple.com/ae/app/id6818141465?pt=126692276&ct={ct}&mt=8"

DOWNLOAD_CSS = """
.get{min-height:100vh;min-height:100svh;max-width:480px;display:flex;flex-direction:column;justify-content:center;text-align:center;padding:32px 24px}
.get h1{margin:0;line-height:0}
.get img{width:100%;max-width:300px;height:auto}
.get .tag{font-size:21px;line-height:1.6;margin:24px 0 28px}
.store{display:block;padding:18px 20px;border-radius:20px;background:var(--accent);color:var(--on-accent);font-weight:700;font-size:22px;line-height:1.4;text-decoration:none}
.store:active{opacity:.85}
.store:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
.get .hint{color:var(--muted);font-size:16px;line-height:1.8;margin:20px 0 0}
.tiktok{background:var(--card);border:2px solid var(--accent);border-radius:20px;padding:18px 18px 14px;margin:0 0 20px;text-align:start}
.tiktok[hidden]{display:none}
.tiktok h2{margin:0 0 8px;font-size:24px;line-height:1.4;text-align:center}
.tiktok ol{margin:0 0 16px;padding-inline-start:28px;font-size:21px;font-weight:700;line-height:1.5}
.tiktok li{margin:8px 0}
.tiktok li::marker{color:var(--accent)}
.copy{display:block;width:100%;padding:13px 16px;border:0;border-radius:16px;background:var(--tint);color:var(--accent);font:inherit;font-weight:700;font-size:19px;cursor:pointer}
.copy:active{opacity:.85}
.copy:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
.tiktok p{margin:10px 0 0;font-size:17px;text-align:center}
.get.in-tiktok{justify-content:flex-start;padding-top:20px}
.in-tiktok img{max-width:180px}
.in-tiktok .tag{font-size:18px;margin:12px 0 16px}
"""

# TikTok's in-app browser blocks the App Store: there (by user agent) the page shows how to open it in the browser.
# Everywhere else the card stays hidden and the page is as it was. The only script on the site; it sends nothing.
TIKTOK_CARD = """<section class="tiktok" id="tiktok" hidden>
<h2>للتحميل من تيك توك:</h2>
<ol>
<li>اضغطي ••• أعلى الشاشة</li>
<li>اختاري «فتح في المتصفح»</li>
<li>اضغطي حمّلي من App Store</li>
</ol>
<button class="copy" id="copy" type="button" aria-live="polite">انسخي اسم التطبيق</button>
<p>أو ابحثي عنه في App Store</p>
</section>
<script>
(function () {
  if (!/TikTok|musical_ly|trill|Bytedance|ttwebview|aweme/i.test(navigator.userAgent)) return;
  var NAME = "DING GOO", card = document.getElementById("tiktok"), button = document.getElementById("copy");
  var label = button.textContent, timer;
  card.hidden = false;
  card.parentNode.classList.add("in-tiktok");
  function show(ok) {
    button.textContent = ok ? "تم النسخ ✓" : "اسم التطبيق: " + NAME;
    clearTimeout(timer);
    if (ok) timer = setTimeout(function () { button.textContent = label; }, 2500);
  }
  function oldCopy() {  // for in-app browsers without the clipboard API
    var field = document.createElement("textarea"), ok = false;
    field.value = NAME;
    field.readOnly = true;
    field.style.cssText = "position:fixed;top:0;left:0;opacity:0;font-size:16px";
    document.body.appendChild(field);
    field.focus({ preventScroll: true });
    field.setSelectionRange(0, NAME.length);
    try { ok = document.execCommand("copy"); } catch (e) {}
    field.remove();
    button.focus({ preventScroll: true });
    return ok;
  }
  button.addEventListener("click", function () {
    if (oldCopy()) return show(true);
    if (!navigator.clipboard) return show(false);
    navigator.clipboard.writeText(NAME).then(function () { show(true); }, function () { show(false); });
  });
})();
</script>
"""


def download(path: str, ct: str) -> str:
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex">
<meta name="color-scheme" content="light dark">
<title>DING GOO — دينغ غو</title>
<link rel="canonical" href="https://{DOMAIN}{path}">
<style>{CSS}{DOWNLOAD_CSS}</style>
</head>
<body>
<main class="get">
<h1><img src="/logo-480.png" width="480" height="308" alt="DING GOO"></h1>
<p class="tag">يحوّل رسائل المدرسة إلى مهام منظّمة لكل طفل، على iPhone و iPad.</p>
{TIKTOK_CARD}<a class="store" href="{html.escape(STORE.format(ct=ct))}">حمّلي من App Store</a>
<p class="hint">إذا ما فتح المتجر، اضغطي ••• ثم فتح في المتصفح، أو ابحثي عن DING GOO في App Store</p>
</main>
</body>
</html>
"""


def build(out: Path = ROOT) -> list[str]:
    files = {
        "index.html": index(),
        "privacy/index.html": legal("privacy-policy", "/privacy", "ar"),
        "terms/index.html": legal("terms", "/terms", "ar"),
        "support/index.html": page("دعم دينغ غو", "/support", article(SUPPORT_AR, "ar")[1]),
        "en/index.html": index("en"),
        "en/privacy/index.html": legal("privacy-policy", "/en/privacy", "en"),
        "en/terms/index.html": legal("terms", "/en/terms", "en"),
        "en/support/index.html": page("DING GOO support", "/en/support", article(SUPPORT_EN, "en")[1], "en"),
        "tiktok/index.html": download("/tiktok", "tt_bio"),
        "tiktok-ad/index.html": download("/tiktok-ad", "tt_jan27"),
        "CNAME": DOMAIN + "\n",                     # GitHub Pages: the custom domain
        ".nojekyll": "",                               # serve the files exactly as they are
    }
    for rel, content in files.items():
        f = out / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding="utf-8")
    return list(files)


if __name__ == "__main__":
    print("✅", ", ".join(build()))
