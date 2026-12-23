#!/usr/bin/env python3
"""Build the WAISS presentation: one self-contained HTML deck with ONE blob that only rotates and
travels between the slides (same shape the whole time, no morphing).

    python3 -X utf8 tools/deck.py                       # every edition's deck + the master deck
    python3 -X utf8 tools/deck.py editions/001.json     # only this edition's deck + the master deck
    node tools/export-deck.js                           # -> exports/<deck>/*.png + waiss-slides.pdf, every edition
    node tools/export-deck.js build/master exports/master

This file has the layouts and the master deck (MASTER: every layout once with [placeholders]). The slides of an edition
are in editions/<NNN>/deck.py (SLIDES); they are built into build/<deck>/, `deck` being a field of editions/<NNN>.json.

Present: open build/<deck>/index.html, arrow keys / space / click (left third = back), F = fullscreen,
#N in the URL jumps to slide N. `index.html?print` is the static layout used for the PDF fallback.

Every layout is a function below returning (cam, html): cam = (zoom, shift-x, shift-y, rotation in degrees)
for the blob on that slide; every content slide uses CONTENT_CAM, so the blob sits still bottom right. Slide copy is English.
Categories for the recap (eyebrow above the title; the order is chronological): Releases, News, Drama.
Tweets: l_tweet, l_tweets, l_tweet_media render static cards in the WAISS look (no embed widget); fill name,
handle, text, and optionally avatar= / media= (image path) in tweet_card().
"""
import base64, importlib.util, json, math, re, shutil, sys
from functools import partial
from pathlib import Path

import qrcode

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render as R  # noqa: E402

ROOT = R.ROOT
INK, MUTED = R.INK, "#66635C"
TILE_BG = "#FCFBF8"
GRAD = "linear-gradient(160deg, #F9F8F4 0%, #F5F3EE 48%, #EDEAE2 100%)"
VARIANT = 0  # the one blob shape used on every slide
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900'
         '&family=IBM+Plex+Mono:wght@400;500&family=Tektur:wght@400..900&family=Space+Grotesk:wght@700&family=Chakra+Petch:wght@600;700&display=swap">')
CORNER = 80  # distance of header / logo from the slide edge


# ------------------------------------------------------------------------------------- helpers
def data_uri(path, mime, fill=None):
    raw = (ROOT / path).read_bytes()
    if fill:  # simple-icons have no fill attribute
        raw = raw.replace(b"<path ", f'<path fill="{fill}" '.encode(), 1)
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


def logo(name, style, cls="abs"):
    return f'<img class="{cls}" src="{data_uri(f"assets/logo/{name}.svg", "image/svg+xml")}" alt="Telos Circle" style="{style}">'


def qr_art(data, icon=None):
    """QR code as dots with softly rounded 'eyes'; optional logo in a round, knocked-out centre.
    Radius 5.5 modules is the largest centre that still decodes reliably (tested with OpenCV, also downscaled)."""
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_H)
    q.add_data(data)
    q.make(fit=True)
    m, n = q.modules, len(q.modules)
    c0, R = n / 2, (min(5.5, n * 0.17) if icon else 0)
    eyes = [(0, 0), (n - 7, 0), (0, n - 7)]
    in_eye = lambda x, y: any(ex <= x < ex + 7 and ey <= y < ey + 7 for ex, ey in eyes)
    in_logo = lambda x, y: icon and math.hypot(x + .5 - c0, y + .5 - c0) < R + .5
    dots = "".join(f'<circle cx="{x + .5}" cy="{y + .5}" r=".45"/>' for y, row in enumerate(m)
                   for x, on in enumerate(row) if on and not in_eye(x, y) and not in_logo(x, y))
    eye = "".join(f'<rect x="{ex + .5}" y="{ey + .5}" width="6" height="6" rx=".7" fill="none" stroke="{INK}" stroke-width="1"/>'
                  f'<rect x="{ex + 2}" y="{ey + 2}" width="3" height="3" rx=".8"/>' for ex, ey in eyes)
    mid = ""
    if icon:
        s = R * 1.42
        mid = (f'<circle cx="{c0}" cy="{c0}" r="{R}" fill="{TILE_BG}" stroke="{INK}" stroke-width=".16"/>'
               f'<image href="{icon}" x="{c0 - s / 2}" y="{c0 - s / 2}" width="{s}" height="{s}"/>')
    return f'<svg viewBox="0 0 {n} {n}" role="img" aria-label="QR {data}"><g fill="{INK}">{dots}{eye}</g>{mid}</svg>'


def qr_tile(data, label, text, icon=None, size=290, side=False):
    if data:
        tile = f'<div class="tile">{qr_art(data, icon)}</div>'
    else:
        tile = '<div class="tile ph"><span class="mono">[QR]</span></div>'
    cap = (f'<div><div class="eyebrow" style="font-size:20px;margin-bottom:6px">{label}</div>'
           f'<div class="u">{text}</div></div>')
    flow = "flex-direction:row;align-items:center;width:auto;gap:44px;" if side else ""
    return f'<div class="qr" style="--s:{size}px;{flow}">{tile}{cap}</div>'


def chrome(i, n, ed, with_logo=True):
    return (f'<div class="abs mono" style="left:{CORNER}px;top:{CORNER - 24}px;right:{CORNER}px;display:flex;'
            f'justify-content:space-between;font-size:22px"><span>WAISS · {ed["edition"]}</span><span>{i:02d} / {n:02d}</span></div>'
            + (logo("telos-circle-by", f"right:{CORNER}px;bottom:{CORNER - 24}px;height:40px") if with_logo else ""))


def wifi_payload(w):
    esc = lambda s: re.sub(r'([\\;,:"])', r"\\\1", s)
    return f'WIFI:T:WPA;S:{esc(w["ssid"])};P:{esc(w["password"])};;'


def eyebrow(text, extra=""):
    return f'<div class="eyebrow" style="{extra}">{text}</div>'


HEAD_TOP = 140  # eyebrow + title of every content slide start here
MODEL_PX = 112  # recap slides about a model: the model name is still the biggest thing on the slide
TITLE_PX = 68   # plain titles on content slides
# Every content slide parks the blob in the same spot, bottom right above the logo, so it stays still while you click
# through; only the framing slides (title, orga, agenda, statement, question, tier list, end) move it.
CONTENT_CAM = (0.24, 0.755, -0.245, 60)
# x axis of the year charts (l_eci, l_cadence, l_labs); another period: pass ticks= along with since= / until=
YEAR_TICKS = (("2025-12-01", "DEC 25"), ("2026-03-01", "MAR 26"), ("2026-06-01", "JUN 26"), ("2026-09-01", "SEP 26"),
              ("2026-11-01", "NOV 26"))
CONTENT_RIGHT = 1600  # content slides keep everything left of this from y=660 down: that corner is the blob's


def model_h(name, size=MODEL_PX, extra=""):
    return f'<h2 style="font-size:{size}px;line-height:.92;margin-top:16px;{extra}">{name}</h2>'


def subline(text, extra=""):
    return f'<div style="font-size:38px;font-weight:600;line-height:1.2;margin-top:10px;{extra}">{text}</div>' if text else ""


def tweet_card(name, handle, text, meta="[10:42 · 3 Oct 2026]",
               width=1000, size=44, avatar=None, media=None, media_h=0, url=None):
    """Static tweet card. avatar / media: image path relative to the repo, or None for a placeholder.
    url: the tweet; the whole card then links to it (a click opens it in a new tab instead of changing slides)."""
    img = lambda path: data_uri(path, "image/" + path.rsplit(".", 1)[-1].replace("jpg", "jpeg"))
    av = f'<img src="{img(avatar)}" alt="">' if avatar else '<span class="mono" style="font-size:20px">[@]</span>'
    x = data_uri("assets/logo/x.svg", "image/svg+xml", INK)
    med = ""
    if media_h:
        inner = f'<img src="{img(media)}" alt="">' if media else '<span class="mono" style="font-size:22px">[Image / screenshot]</span>'
        med = f'<div class="media" style="height:{media_h}px">{inner}</div>'
    tag = f'a href="{url}" target="_blank" rel="noopener"' if url else "div"
    return (f'<{tag} class="tw" style="width:{width}px"><div class="head"><div class="av">{av}</div>'
            f'<div class="who"><b>{name}</b><span>{handle}</span></div><img class="x" src="{x}" alt="X"></div>'
            f'<div class="body" style="font-size:{size}px">{text}</div>{med}'
            f'<div class="foot"><span>{meta}</span></div></{tag.split()[0]}>')


# The original shader shortens spikes that point at the camera, so the shape changed while the blob rotated.
# Here the spike length is fixed in object space: rotation is then the only thing that moves.
_FACING = "float facing = dot(unorient(n), normalize(vec3(0.0, 0.35, 4.6)));"
assert _FACING in R.FS
FS = R.FS.replace(_FACING, "float facing = dot(vec3(n.x, 0.9394 * n.y + 0.3429 * n.z, -0.3429 * n.y + 0.9394 * n.z), "
                           "normalize(vec3(0.0, 0.35, 4.6)));")


SPIKE = 0.8  # uSpike


def blob_shader():
    """FS with the spike geometry as uniforms (computed here) instead of local arrays that initSpikes() fills per
    pixel: the same picture, about 30 % faster on phones, where dynamically indexed local arrays are slow. Valid because
    FS fixes the spikes in object space and uSpike stays at SPIKE. Used by the deck and the website."""
    fs = FS
    assert "float facing = dot(vec3(n.x, 0.9394 * n.y + 0.3429 * n.z, -0.3429 * n.y + 0.9394 * n.z)" in fs
    rx = r"gDir\[(\d+)\] = normalize\(vec3\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)\); gTip\[\d+\] = spikeTip\(gDir\[\d+\], ([\d.]+), ([\d.]+)\);"
    spikes = re.findall(rx, fs)
    assert len(spikes) == 14
    cam = [0, 0.35, 4.6]
    cam = [c / sum(x * x for x in cam) ** .5 for c in cam]
    dirs, tips = [], []
    for _, *v in spikes:
        x, y, z, ln, r = map(float, v)
        n = [c / (x * x + y * y + z * z) ** .5 for c in (x, y, z)]
        facing = n[0] * cam[0] + (0.9394 * n[1] + 0.3429 * n[2]) * cam[1] + (-0.3429 * n[1] + 0.9394 * n[2]) * cam[2]
        t = min(1, max(0, (facing - 0.42) / 0.36))
        k = 1 - t * t * (3 - 2 * t)                            # spikeTip(), as in the shader
        m = 0.55 + (1.08 + 0.32 * ln * SPIKE - 0.55) * k
        dirs += [round(c, 6) for c in n]
        tips += [round(c * m, 6) for c in n] + [round(r * 1.15 * (0.7 + 0.3 * k), 6)]
    decl = "vec3 gDir[14]; vec4 gTip[14];"
    assert fs.count(decl) == 1
    fs = re.sub(r"\n  gDir\[\d+\] = normalize[^\n]*", "", fs.replace(decl, "uniform vec3 gDir[14]; uniform vec4 gTip[14];"))
    assert "gDir[0] =" not in fs
    return {"fs": fs, "dirs": dirs, "tips": tips, "spike": SPIKE}


# ------------------------------------------------------------------------------------ layouts
def hack_chip(text, font, bg, fg, size=34):
    """A hackathon as a mention only: its own typeface and colours, no artwork, no dates."""
    return (f'<div style="font-family:{font};font-weight:700;font-size:{size}px;line-height:1;letter-spacing:.02em;'
            f'background:{bg};color:{fg};padding:22px 34px;border-radius:18px">{text}</div>')


def l_orga(ed):
    # "wifi" in the edition: off unless set. false / missing = no WLAN tile, true = placeholder tile,
    # {"ssid", "password"} = tile with a join-the-network QR code.
    w = ed.get("wifi") or False
    wlan = ("" if w is False else qr_tile(None, "WLAN", "[Network]<br>[Password]", size=400) if w is True
            else qr_tile(wifi_payload(w), "WLAN", f'{w["ssid"]}<br>{w["password"]}', size=400))
    ln = qr_tile(ed["links"]["linkedin"], "LinkedIn", "/in/pwimberger",
                 data_uri("assets/logo/linkedin.svg", "image/svg+xml", INK), 200, side=True)
    photo = data_uri("assets/people/peter.webp", "image/webp")
    html = (
        # Telos Circle + its hackathons
        logo("telos-circle-wortmarke", "left:120px;top:190px;height:100px")
        + '<div class="abs" style="left:120px;top:326px;width:1200px;font-size:36px;line-height:1.35">'
          'Vienna-based nonprofit fostering interdisciplinary innovation across science, technology and entrepreneurship. '
          'Home of the WAISS.</div>'
        + f'<div class="abs eyebrow" style="left:120px;top:462px">Hackathons</div>'
        + '<div class="abs" style="left:120px;top:516px;display:flex;gap:28px">'
        + hack_chip("OpenClaw HACK_001", "'Space Grotesk',sans-serif", "#0A0A0A", "#CCFF00")
        + hack_chip("HACK_002", "'Chakra Petch',sans-serif", "#070D11", "#35F39A")
        + '</div>'
        # Peter, with his LinkedIn code at the same height as the photo
        + f'<img class="abs" src="{photo}" alt="Peter" style="left:130px;top:790px;width:160px;height:200px;object-fit:cover;'
          f'object-position:50% 20%;border-radius:26px;outline:2px solid {INK};outline-offset:8px">'
        + '<div class="abs" style="left:350px;top:786px;width:470px"><h2 style="font-size:50px">Peter Wimberger</h2>'
          '<div class="mono" style="font-size:22px;margin:10px 0 22px">@topsrek</div>'
          '<div class="eyebrow" style="font-size:18px;margin-bottom:6px">Projects</div>'
          '<div style="font-size:30px;font-weight:500">Intercortex, Machine Literacy</div></div>'
        + f'<div class="abs" style="left:870px;top:790px">{ln}</div>'
        + (f'<div class="abs" style="left:1400px;top:190px">{wlan}</div>' if wlan else ""))
    return (0.7, 0.72, -0.58, 200), html


def l_agenda(ed):
    rows = [("01", "AI recap of the month", "20 min"), ("02", "Show &amp; Tell", "short talks"),
            ("03", "Open round &amp; questions", "open end")]
    r = "".join(f'<div class="row"><span class="n">{a}</span><span class="t">{b}</span><span class="d">{c}</span></div>'
                for a, b, c in rows)
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:800px">{eyebrow("Agenda")}'
            f'<h2 style="font-size:96px;margin:20px 0 56px">Tonight</h2>{r}</div>')
    return (1.1, 0.62, 0.0, 340), html


def l_website(ed, url="https://waiss.teloscircle.com", repo="https://github.com/topsrek/waiss",
              mail="events@teloscircle.com"):
    """The edition's website (slides, past editions) as a QR code, plus how to bring a talk next time.
    Links are real <a> elements: clicking one opens it instead of advancing the deck."""
    short = lambda u: u.replace("https://", "").rstrip("/")
    QR = 300
    tel = data_uri("assets/logo/telos-circle.svg", "image/svg+xml")
    gh = data_uri("assets/logo/github.svg", "image/svg+xml", INK)
    env = (f'<svg viewBox="0 0 24 24" width="44" height="44" fill="none" stroke="{INK}" stroke-width="2" '
           f'stroke-linejoin="round"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M3 6.5l9 6.5 9-6.5"/></svg>')
    a = f'color:{INK};text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:8px'
    row = lambda icon, html: (f'<div style="display:flex;align-items:center;gap:26px;font-size:40px;font-weight:600;'
                              f'margin-top:34px">{icon}<span>{html}</span></div>')
    qr = f'<div class="qr" style="--s:{QR}px"><div class="tile">{qr_art(url, tel)}</div></div>'
    html = (f'<div class="abs" style="left:132px;top:{HEAD_TOP}px;display:flex;align-items:center;gap:64px">{qr}'
            f'<div>{eyebrow("Slides &amp; website")}'
            f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px"><a href="{url}" style="{a};text-decoration-thickness:4px">'
            f'{short(url)}</a></h2>'
            f'<div style="font-size:34px;color:{MUTED};margin-top:22px">Tonight&#8217;s slides, past and upcoming editions.</div></div></div>'
            f'<div class="abs" style="left:120px;right:120px;top:{HEAD_TOP + QR + 60}px;border-top:2px solid {INK}"></div>'
            f'<div class="abs" style="left:120px;top:{HEAD_TOP + QR + 100}px;width:1300px">'
            f'<h3 style="font-size:56px;font-weight:700;line-height:1.1;letter-spacing:-.01em">Want to present something next time?</h3>'
            + row(f'<img src="{gh}" alt="GitHub" style="width:44px;height:44px">',
                  f'Open a pull request on <a href="{repo}" style="{a}">{short(repo)}</a>')
            + row(env, f'or email <a href="mailto:{mail}" style="{a}">{mail}</a>')
            + f'<div class="mono" style="font-size:24px;margin-top:44px;color:{MUTED};line-height:1.4">'
              f'HTML preferred &#183; PPT and PDF work too</div></div>')
    return (0.42, 0.66, -0.55, 160), html


def l_story(ed, cat="Releases", date="[03 Oct]", head="[Headline of the story]", ctx="[One sentence of context]",
            head_size=120):
    """One story of the recap, in chronological order. The category (Releases / News / Drama) is the subtitle."""
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1150px">{eyebrow(cat)}'
            f'<div style="font-family:\'Tektur\',sans-serif;font-weight:400;font-size:56px;line-height:1;color:{MUTED};margin-top:24px">{date}</div>'
            f'<h2 style="font-size:{head_size}px;margin-top:28px">{head}</h2>'
            f'<div style="font-size:40px;line-height:1.3;margin-top:44px;color:{MUTED}">{ctx}</div></div>')
    return CONTENT_CAM, html


def l_tweet(ed, cat="Drama", model=None, **card_kw):
    kw = dict(name="[Name]", handle="[@handle]", text="[The tweet, in full. Short enough to read from the back row.]",
              width=1060, size=50)
    card = tweet_card(**{**kw, **card_kw})
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px">{eyebrow(cat)}{model_h(model) if model else ""}</div>'
            f'<div class="abs" style="left:130px;top:{340 if model else 230}px">{card}</div>')
    return CONTENT_CAM, html


def l_tweets(ed):
    a = tweet_card("[Name]", "[@handle]", "[First tweet]", width=700, size=40)
    b = tweet_card("[Name]", "[@reply]", "[The reply, or the other side of it]", width=700, size=40)
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px">{eyebrow("Drama")}</div>'
            f'<div class="abs" style="left:130px;top:230px">{a}</div>'
            f'<div class="abs" style="left:{CONTENT_RIGHT - 700}px;top:290px">{b}</div>')
    return CONTENT_CAM, html


def l_tweet_media(ed, cat="News", model=None, **card_kw):
    kw = dict(name="[Name]", handle="[@handle]", text="[Tweet text with a screenshot or chart attached.]",
              width=900, size=40, media_h=300)
    card = tweet_card(**{**kw, **card_kw})
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px">{eyebrow(cat)}{model_h(model) if model else ""}</div>'
            f'<div class="abs" style="left:130px;top:{340 if model else 230}px">{card}</div>')
    return CONTENT_CAM, html


def l_drei(ed, cat="Roundup", head="[What changed in everyday work]", model=None,
           items=tuple((c, f"[Item {k}]", "[One sentence on why it matters]") for k, c in zip("ABC", ("Releases", "News", "Drama")))):
    cards = "".join(
        f'<div style="border-top:2px solid {INK};padding-top:22px;display:flex;flex-direction:column;gap:14px">'
        f'<span class="eyebrow" style="font-size:20px">{c}</span>'
        f'<strong style="font-size:48px;font-weight:700">{item}</strong>'
        f'<span style="font-size:32px;color:{MUTED};line-height:1.3">{why}</span></div>'
        for c, item, why in items)
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:120px;right:{1920 - CONTENT_RIGHT}px;top:{430 if model else 340}px;display:grid;'
            f'grid-template-columns:repeat(3,minmax(0,1fr));gap:56px">{cards}</div>')
    return CONTENT_CAM, html


def l_zahl(ed, cat="Number of the month", num="[73 %]", text="[What the number means, in one sentence]", src="[link]",
           model=None):
    html = (f'<div class="abs" style="left:100px;top:{HEAD_TOP}px">{eyebrow(cat, "margin-left:20px")}'
            + (model_h(model, extra="margin-left:20px") if model else "")
            + f'<h2 style="font-size:{140 if model else 360}px;line-height:1;margin:{"36px 0 0 20px" if model else "10px 0 0"}">{num}</h2>'
            f'<div style="font-size:44px;margin:10px 0 0 20px;width:{1000 if model else 900}px;line-height:1.25">{text}</div>'
            f'<div class="mono" style="font-size:20px;margin:28px 0 0 20px">Source: {src}</div></div>')
    return CONTENT_CAM, html


def l_text(ed, cat="Takeaways", head="[Title]", model=None, items=(), text="", note="", size=44):
    """Text only: a short list (items) or a paragraph (text) under eyebrow + title, e.g. takeaways or the term of the month.
    items: strings, or (lead, rest) pairs whose lead is set bold; they are numbered 01, 02, ... text: one paragraph,
    <br><br> for a second one. With model= the name (or the term) is the biggest thing on the slide, head its subline."""
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    if items:
        body = "".join(
            f'<div style="display:flex;gap:40px;align-items:baseline;border-top:2px solid {INK};padding:24px 0 26px">'
            f'<span class="mono" style="font-size:24px;width:56px;flex:none">{k:02d}</span>'
            f'<span style="font-size:{size}px;line-height:1.25;font-weight:500">'
            + (f'<strong style="font-weight:700">{it[0]}</strong> {it[1]}' if isinstance(it, tuple) else it)
            + '</span></div>' for k, it in enumerate(items, 1))
    else:
        body = f'<div style="font-size:{size}px;line-height:1.35;font-weight:500">{text}</div>'
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:120px;top:{430 if model else 340}px;width:1340px">{body}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return CONTENT_CAM, html


def l_talk(ed):
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:900px">{eyebrow("Show &amp; Tell")}'
            f'<h2 style="font-size:{TITLE_PX}px;margin:16px 0 48px">[Talk title]</h2>'
            f'<div style="font-size:40px;font-weight:600">[Name]</div>'
            f'<div style="font-size:32px;color:{MUTED};margin-top:8px">[Role · @handle]</div></div>'
            f'<div class="abs" style="left:1100px;top:{HEAD_TOP}px;width:700px;height:440px;border:2px solid {INK};'
            f'background:rgba(255,255,255,.55);display:flex;align-items:center;justify-content:center">'
            f'<span class="mono" style="font-size:24px">[Screenshot / demo]</span></div>')
    return CONTENT_CAM, html


def l_statement(ed, text="[One sentence that sticks.]", src="[Source]", size=150, top=340, model=None):
    html = (f'<div class="abs" style="left:160px;right:160px;top:{top}px;text-align:center">'
            + (model_h(model, extra="margin:0 0 56px") if model else "")
            + f'<h2 style="font-size:{size}px;line-height:{1.1 if model else .98};font-weight:{600 if model else 800}">{text}</h2>'
            f'<div class="mono" style="font-size:24px;margin-top:48px;color:{INK}">— {src}</div></div>')
    return (2.3, 0.0, -0.02, 150), html


def l_frage(ed, q="What surprised you this month?", cat="Open round", size=100):
    html = (f'<div class="abs" style="left:160px;right:160px;top:200px;text-align:center">{eyebrow(cat)}'
            f'<h2 style="font-size:{size}px;line-height:1.02;margin-top:36px">{q}</h2></div>')
    return (1.0, 0.0, -0.62, 240), html


def l_fullscreen(ed, img="assets/recap/ai-tier-list.jpg", bg="#121214", credit="@SadAlbert10 on X"):
    """One image, as large as the slide allows (fit to height, centred) on a matching dark field; no chrome."""
    src = data_uri(img, "image/" + img.rsplit(".", 1)[-1].replace("jpg", "jpeg"))
    html = (f'<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:{bg};display:flex;'
            f'align-items:center;justify-content:center"><img src="{src}" alt="" style="max-width:100%;max-height:100%"></div>'
            f'<div class="abs mono" style="right:28px;bottom:24px;font-size:16px;color:#8A877F;'
            f'writing-mode:vertical-rl;transform:rotate(180deg)">{credit}</div>')
    return (1.0, 0.0, -0.62, 240), html


def l_ende(ed):
    L = ed["links"]
    short = lambda u: u.replace("https://", "").rstrip("/")
    icon = lambda f, fill=INK: data_uri(f"assets/logo/{f}.svg", "image/svg+xml", fill if f != "telos-circle" else None)
    qrs = "".join(qr_tile(L[k], lab, short(L[k]), icon(ic), 360) for k, lab, ic in (
        ("telos", "Telos Circle · Links", "telos-circle"), ("discord", "Discord", "discord"),
        ("github", "Slides · GitHub", "github")))
    html = (f'<div class="abs" style="left:120px;top:190px"><h2 style="font-size:130px">See you next time.</h2></div>'
            f'<div class="abs" style="left:130px;top:400px;display:flex;gap:80px">{qrs}</div>'
            f'<div class="abs" style="left:120px;bottom:{CORNER + 20}px;font-size:56px;font-weight:500;letter-spacing:-.01em">'
            f'Want to present next time? Talk to <strong style="font-weight:700">Peter</strong>.</div>')
    return (1.0, 1.0, 0.0, 300), html


def l_bench(ed, cat="Benchmarks", head="[Headline]", panels=(), note="", hi=0, top=340, lab_w=190, model=None, width=None,
            cam=CONTENT_CAM):
    """Small multiples of horizontal bars, one panel per benchmark.
    panels: (title, subtitle, [(model, value), ...][, {"max": 100, "fmt": "{:.1f}"}]); the scale runs 0..max per panel.
    Row `hi` of every panel is drawn in ink, the rest muted. Every bar carries its model name and value,
    so identity never depends on colour."""
    def panel(title, sub, rows, opt=None):
        opt = opt or {}
        top_v, fmt, row_h, bar_h = opt.get("max", 100), opt.get("fmt", "{:.1f}"), opt.get("row", 56), opt.get("bar", 34)
        r = "".join(
            f'<div style="display:grid;grid-template-columns:{lab_w}px 1fr;align-items:center;gap:18px;height:{row_h}px">'
            f'<span class="mono" style="font-size:19px;line-height:1.2;color:{INK if k == hi else MUTED};letter-spacing:.04em">{m}</span>'
            f'<div style="display:flex;align-items:center;gap:14px;border-left:2px solid {INK};height:100%">'
            f'<div style="width:{v / top_v * 72:.1f}%;height:{bar_h}px;border-radius:0 4px 4px 0;'
            f'background:{INK if k == hi else "#C9C5BB"}"></div>'
            f'<span style="font-size:{30 if k == hi else 24}px;font-weight:{700 if k == hi else 500};'
            f'color:{INK if k == hi else MUTED};font-variant-numeric:tabular-nums">{fmt.format(v)}</span></div></div>'
            for k, (m, v) in enumerate(rows))
        head = (f'<strong style="font-size:40px;font-weight:700;display:block">{title}</strong>'
                f'<span style="font-size:24px;color:{MUTED};display:block;margin:6px 0 26px">{sub}</span>') if title else ""
        return f'<div style="border-top:2px solid {INK};padding-top:{22 if title else 14}px">{head}{r}</div>'
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    top = max(top, 430) if model else top
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:120px;right:{1920 - CONTENT_RIGHT}px;top:{top}px;display:grid;'
            f'grid-template-columns:repeat({len(panels)},minmax(0,1fr));gap:64px;{"width:%dpx" % width if width else ""}">{"".join(panel(*p) for p in panels)}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return cam, html


def l_eci(ed, cat="Benchmarks · Epoch AI", model=None, head="", csv="assets/recap/eci_scores.csv", since="2025-11-10",
          hi="Claude Fable 5.2", label=(), note="", ymin=135, ymax=180, ticks=YEAR_TICKS):
    """Release date vs. Epoch Capabilities Index, drawn from Epoch's CSV (epoch.ai/data/eci_scores.csv) as inline SVG.
    Every model since `since` is a muted dot; a new record at release is an ink dot on the frontier step line.
    `label`: {display name: (dx, dy, text-anchor)} for the frontier points that get a direct label."""
    import csv as _csv
    from datetime import date
    rows = [r for r in _csv.DictReader((ROOT / csv).open(encoding="utf-8")) if r["eci"] and r["date"]]
    rows.sort(key=lambda r: (r["date"], -float(r["eci"])))
    d0, d1 = date.fromisoformat(since), max(date.fromisoformat(r["date"]) for r in rows)
    W, H, L, T, Rr, B = 1680, 470, 70, 20, 250, 50  # svg size and plot margins; the right margin holds the last label
    X = lambda d: L + (date.fromisoformat(d) - d0).days / (d1 - d0).days * (W - L - Rr)
    Y = lambda v: T + (ymax - v) / (ymax - ymin) * (H - T - B)
    best = max((float(r["eci"]) for r in rows if r["date"] < since), default=ymin)
    front, dots = [], []
    for r in rows:
        v = float(r["eci"])
        if r["date"] >= since:
            (front if v > best else dots).append(r)
        best = max(best, v)
    x_end = W - Rr + 40
    grid = "".join(f'<line x1="{L}" x2="{x_end}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#D9D5CC" stroke-width="1"/>'
                   f'<text x="{L - 16}" y="{Y(v) + 7:.1f}" text-anchor="end" class="ax">{v}</text>'
                   for v in range(140, ymax + 1, 10))
    months = "".join(f'<text x="{X(d):.1f}" y="{H - 12}" text-anchor="middle" class="ax">{lab}</text>'
                     f'<line x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{H - B}" y2="{H - B + 8}" stroke="{INK}" stroke-width="2"/>'
                     for d, lab in ticks)
    pts = [(X(r["date"]), Y(float(r["eci"]))) for r in front]
    path = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for (x0, y0), (x, y) in zip(pts, pts[1:]):
        path += f" L{x:.1f},{y0:.1f} L{x:.1f},{y:.1f}"
    muted = "".join(f'<circle cx="{X(r["date"]):.1f}" cy="{Y(float(r["eci"])):.1f}" r="7" fill="#C9C5BB"/>' for r in dots)
    ink = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{13 if r["Display name"] == hi else 8}" fill="{INK}" '
                  f'stroke="#F5F3EE" stroke-width="3"/>' for r, (x, y) in zip(front, pts))
    h = next(r for r in front if r["Display name"] == hi)
    ci = (f'<line x1="{X(h["date"]):.1f}" x2="{X(h["date"]):.1f}" y1="{Y(float(h["eci_ci_low"])):.1f}" '
          f'y2="{Y(min(float(h["eci_ci_high"]), ymax)):.1f}" stroke="{INK}" stroke-width="2"/>')
    labs = ""
    for r, (x, y) in zip(front, pts):
        if r["Display name"] not in label:
            continue
        big = r["Display name"] == hi
        name = r["Display name"].replace("Claude ", "")
        dx, dy, anchor = (30, 12, "start") if big else label[r["Display name"]]
        labs += (f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" '
                 f'text-anchor="{anchor}" class="{"lb hi" if big else "lb"}">'
                 f'{name} · {float(r["eci"]):.0f}</text>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible;display:block">'
           f'<style>.ax{{font:400 20px "IBM Plex Mono",monospace;fill:{MUTED};letter-spacing:.04em}}'
           f'.lb{{font:500 24px Archivo,sans-serif;fill:{MUTED}}}.lb.hi{{font-weight:700;font-size:36px;fill:{INK}}}</style>'
           f'{grid}<line x1="{L}" x2="{L}" y1="{T - 10}" y2="{H - B}" stroke="{INK}" stroke-width="2"/>'
           f'<line x1="{L}" x2="{x_end}" y1="{H - B}" y2="{H - B}" stroke="{INK}" stroke-width="2"/>{months}'
           f'{muted}<path d="{path}" fill="none" stroke="{INK}" stroke-width="2"/>{ci}{ink}{labs}</svg>')
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:70px;top:420px">{svg}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return CONTENT_CAM, html


MEDIA = []  # files the slides load on demand: copied to <deck>/media/ by main()


def l_tweet_video(ed, cat="Community", model=None, head="", video=None, poster=None, ratio=2.0, **card_kw):
    """Model name + subline + a small tweet card on the left, the tweet's video large on the right.
    The video is a file next to the deck (media/, see MEDIA), not part of the HTML: it is fetched only when someone
    clicks it, then plays muted and looped, filling the whole slide; a click pauses it and puts it back, leaving the
    slide rewinds it. Its poster (embedded) stands in until then and in the PNG / PDF export."""
    kw = dict(name="[Name]", handle="[@handle]", text="[Tweet text]", width=580, size=28)
    card = tweet_card(**{**kw, **card_kw})
    vw = 860
    if video:
        MEDIA.append(video)
        vid = (f'<div class="vid" style="width:{vw}px;height:{vw / ratio:.0f}px">'
               f'<video class="clip" data-src="media/{Path(video).name}" poster="{data_uri(poster, "image/jpeg")}" '
               f'muted loop playsinline preload="none" tabindex="-1"></video>'
               f'<div class="play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></div></div>')
    else:  # master deck: a placeholder box
        vid = (f'<div style="width:{vw}px;height:{vw / ratio:.0f}px;border:2px solid {INK};border-radius:18px;'
               f'background:rgba(255,255,255,.55);display:flex;align-items:center;justify-content:center">'
               f'<span class="mono" style="font-size:24px">[Video]</span></div>')
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:600px">{eyebrow(cat)}{model_h(model) if model else ""}'
            f'{subline(head)}</div>'
            f'<div class="abs" style="left:130px;top:420px">{card}</div>'
            f'<div class="abs" style="left:{CONTENT_RIGHT - vw}px;top:380px">{vid}</div>')
    return CONTENT_CAM, html


LAB_LOGO = {"OpenAI": "openai", "Anthropic": "anthropic", "Moonshot": "kimi", "Mistral": "mistral",
            "DeepSeek": "deepseek", "Z.ai": "zai"}  # assets/logo/labs/*.svg, lobehub icons (mono, currentColor)


# Brand colours for the mono logos; a logo not listed here stays in ink (its brand is black anyway).
BRAND = {"anthropic": "#D97757", "mistral": "#FA520F", "deepseek": "#4D6BFE", "meta": "#0467DF", "netflix": "#E50914",
         "react": "#087EA4", "twitch": "#9146FF", "ycombinator": "#F0652F", "youtube": "#FF0000"}


def lab_logo(lab, size):
    raw = (ROOT / f"assets/logo/labs/{LAB_LOGO[lab]}.svg").read_text(encoding="utf-8").replace(
        "currentColor", BRAND.get(LAB_LOGO[lab], INK))
    return (f'<img src="data:image/svg+xml;base64,{base64.b64encode(raw.encode()).decode()}" alt="{lab}" '
            f'style="width:{size}px;height:{size}px;display:block">')


def l_tweet_stack(ed, cat="Community", model=None, head="", series=(), bars=(), hi=None, ymax=4, note="", **card_kw):
    """Model name + subline top left, the tweet top right, under both a stacked bar chart rebuilt from the tweet's image.
    series: [(name, colour)], bottom to top. bars: [(label, lab, total, [part per series])]: the parts are read off the
    original image and only set the proportions, the stack is scaled to `total` (the number the source prints).
    Each bar gets its lab's logo under the axis (LAB_LOGO); bar `hi` is drawn in ink and bold."""
    kw = dict(name="[Name]", handle="[@handle]", text="[Tweet text]", width=740, size=32)
    card = tweet_card(**{**kw, **card_kw})
    W, H, T, B = CONTENT_RIGHT - 120, 520, 52, 130  # svg size; T = room for the value labels, B = logos + names
    slot = W / max(len(bars), 1)
    bw = min(78, slot * .56)
    Y = lambda v: T + (1 - v / ymax) * (H - T - B)
    grid = "".join(f'<line x1="0" x2="{W}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#D9D5CC" stroke-width="1" '
                   f'stroke-dasharray="4 6"/>' for v in range(1, int(ymax) + 1))
    out, foot = "", ""
    for k, (lab_txt, lab, total, parts) in enumerate(bars):
        x, s, y = k * slot + (slot - bw) / 2, sum(parts), H - B
        on = lab_txt == hi
        for (_, col), p in zip(series, parts):
            h = p / s * total / ymax * (H - T - B)
            if h > .5:
                out += f'<rect x="{x:.1f}" y="{y - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{col}"/>'
            y -= h
        out += f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{H - B - y:.1f}" fill="url(#stripes)"/>'
        out += (f'<text x="{x + bw / 2:.1f}" y="{y - 14:.1f}" text-anchor="middle" class="{"v hi" if on else "v"}">'
                f'{total:.2f}</text>')
        foot += (f'<div style="position:absolute;left:{k * slot:.1f}px;width:{slot:.1f}px;top:{H - B + 18}px;display:flex;'
                 f'flex-direction:column;align-items:center;gap:12px">{lab_logo(lab, 40)}'
                 f'<span class="mono" style="font-size:{19 if on else 17}px;line-height:1.2;text-align:center;'
                 f'font-weight:{700 if on else 400};color:{INK if on else MUTED}">{lab_txt}</span></div>')
    # stripes like the original: thin background lines across every bar
    stripes = (f'<pattern id="stripes" width="8" height="9" patternUnits="userSpaceOnUse">'
               f'<rect y="7" width="8" height="2" fill="#F5F3EE"/></pattern>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible;display:block">'
           f'<defs>{stripes}</defs>'
           f'<style>.v{{font:600 24px "IBM Plex Mono",monospace;fill:{MUTED}}}.v.hi{{font-weight:700;font-size:32px;fill:{INK}}}</style>'
           f'{grid}{out}'
           f'<line x1="0" x2="{W}" y1="{H - B}" y2="{H - B}" stroke="{INK}" stroke-width="2"/></svg>')
    legend = "".join(f'<span style="display:flex;align-items:center;gap:14px"><span style="width:34px;height:34px;'
                     f'border-radius:4px;background:{col}"></span>{name}</span>' for name, col in series)
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:860px">{eyebrow(cat)}{model_h(model) if model else ""}'
            f'{subline(head)}</div>'
            f'<div class="abs" style="right:{CORNER}px;top:{CORNER + 20}px">{card}</div>'
            f'<div class="abs" style="left:120px;top:420px;display:flex;gap:44px;font-size:32px;font-weight:600">{legend}</div>'
            f'<div class="abs" style="left:120px;top:470px;width:{W}px;height:{H}px">{svg}{foot}</div>'
            f'<div class="abs mono" style="left:120px;bottom:44px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return CONTENT_CAM, html


def l_table(ed, cat="Benchmarks", model=None, head="", cols=(), rows=(), strong=(), note="", top=430, row_h=56,
            cam=CONTENT_CAM):
    """A plain table for numbers people compare across a row. cols: [(label, width px, align)], rows: [[cell, ...]].
    Rows whose first cell is in `strong` are drawn in ink and bold, the rest muted; a row starting with None is a
    divider labelled by its second cell. A table wider than the room left of the blob gets its widest column narrowed
    (its text wraps instead)."""
    over = sum(w for _, w, _ in cols) + 28 * (len(cols) - 1) - (CONTENT_RIGHT - 120)
    if over > 0:
        k = max(range(len(cols)), key=lambda i: cols[i][1])
        cols = [(c, w - over, a) if i == k else (c, w, a) for i, (c, w, a) in enumerate(cols)]
    def cells(vals, style):
        return "".join(f'<div style="width:{w}px;text-align:{a};{style}">{v}</div>' for (_, w, a), v in zip(cols, vals))
    hdr = (f'<div class="mono" style="display:flex;gap:28px;font-size:19px;letter-spacing:.06em;color:{MUTED};'
           f'border-bottom:2px solid {INK};padding-bottom:12px">{cells([c[0] for c in cols], "")}</div>')
    body = ""
    for r in rows:
        if r[0] is None:
            body += (f'<div class="mono" style="font-size:17px;letter-spacing:.08em;color:{MUTED};padding:16px 0 4px;'
                     f'border-bottom:1px solid #D9D5CC">{r[1]}</div>')
            continue
        on = r[0] in strong
        body += (f'<div style="display:flex;gap:28px;align-items:center;height:{row_h}px;border-bottom:1px solid #D9D5CC;'
                 f'font-size:{30 if on else 26}px;font-weight:{700 if on else 500};color:{INK if on else MUTED};'
                 f'font-variant-numeric:tabular-nums">{cells(r, "")}</div>')
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:120px;top:{top}px">{hdr}{body}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return cam, html


VALS_NAMES = {"anthropic/claude-fable-5-2": "Fable 5.2", "anthropic/claude-opus-5-5": "Opus 5.5",
              "anthropic/claude-sonnet-5-5": "Sonnet 5.5", "anthropic/claude-haiku-5-5": "Haiku 5.5",
              "google/gemini-4-carbon": "Gemini 4 Carbon", "google/gemini-4-argon": "Gemini 4 Argon",
              "meta/muse-wonder-full": "Muse Wonder Full", "meta/muse-ember": "Muse Ember",
              "openai/gpt-6-astra": "GPT-6 Astra", "openai/gpt-6.1-sol": "GPT-6.1 Sol", "openai/gpt-6.1-terra": "GPT-6.1 Terra",
              "openai/gpt-6-luna": "GPT-6 Luna", "deepseek/deepseek-v4.1-flash-1017": "DeepSeek V4.1 Flash"}


def vals_models(path="assets/recap/vals_index.json"):
    return {m["id"]: m for m in json.loads((ROOT / path).read_text(encoding="utf-8"))["models"] if m["accuracy"] and m["cost_per_test"]}


def l_pareto(ed, cat="Benchmarks · Vals AI", model=None, head="", hi="anthropic/claude-fable-5-2", label=None, note="",
             xmin=0.1, xmax=40, ymin=20, ymax=75, data="assets/recap/vals_index.json"):
    """Vals Index: accuracy vs. cost per task (log x), from a vals_index.json (`data`). Muted dots for every model,
    the Pareto frontier (nothing both cheaper and better) as an ink step line. label: {model id: (dx, dy, anchor)}."""
    ms = vals_models(data)
    W, H, L, T, Rr, B = CONTENT_RIGHT - 30, 470, 70, 20, 40, 50  # placed at x=70: the plot ends at CONTENT_RIGHT
    X = lambda c: L + (math.log10(c) - math.log10(xmin)) / (math.log10(xmax) - math.log10(xmin)) * (W - L - Rr)
    Y = lambda v: T + (ymax - v) / (ymax - ymin) * (H - T - B)
    pts = sorted(ms.values(), key=lambda m: (m["cost_per_test"], -m["accuracy"]))
    front, best = [], -1
    for m in pts:
        if m["accuracy"] > best:
            front.append(m); best = m["accuracy"]
    fid = {m["id"] for m in front}
    grid = "".join(f'<line x1="{L}" x2="{W - Rr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#D9D5CC" stroke-width="1"/>'
                   f'<text x="{L - 16}" y="{Y(v) + 7:.1f}" text-anchor="end" class="ax">{v}%</text>' for v in range(ymin, ymax + 1, 10))
    ticks = "".join(f'<text x="{X(c):.1f}" y="{H - 12}" text-anchor="middle" class="ax">${c:g}</text>'
                    f'<line x1="{X(c):.1f}" x2="{X(c):.1f}" y1="{H - B}" y2="{H - B + 8}" stroke="{INK}" stroke-width="2"/>'
                    for c in (0.1, 0.3, 1, 3, 10, 30))
    path = f"M{X(front[0]['cost_per_test']):.1f},{Y(front[0]['accuracy']):.1f}"
    for a, b in zip(front, front[1:]):
        path += f" L{X(b['cost_per_test']):.1f},{Y(a['accuracy']):.1f} L{X(b['cost_per_test']):.1f},{Y(b['accuracy']):.1f}"
    dots = ""
    for m in sorted(ms.values(), key=lambda m: (m["id"] in fid, m["id"] == hi)):
        x, y = X(m["cost_per_test"]), Y(m["accuracy"])
        on = m["id"] in fid or m["id"] in (label or {})
        r = 13 if m["id"] == hi else 8 if on else 7
        if m["id"] == hi or m["id"] in (label or {}):
            e = m["stderr"]
            dots += f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(m["accuracy"] + e):.1f}" y2="{Y(m["accuracy"] - e):.1f}" stroke="{INK}" stroke-width="2"/>'
        dots += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{INK if on else "#C9C5BB"}"'
                 + (f' stroke="#F5F3EE" stroke-width="3"/>' if on else '/>'))
    labs = ""
    for mid, (dx, dy, anchor) in (label or {}).items():
        m = ms[mid]
        big = mid == hi
        labs += (f'<text x="{X(m["cost_per_test"]) + dx:.1f}" y="{Y(m["accuracy"]) + dy:.1f}" text-anchor="{anchor}" '
                 f'class="{"lb hi" if big else "lb"}">{VALS_NAMES.get(mid, mid)} · {m["accuracy"]:.1f}%</text>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible;display:block">'
           f'<style>.ax{{font:400 20px "IBM Plex Mono",monospace;fill:{MUTED};letter-spacing:.04em}}'
           f'.lb{{font:500 24px Archivo,sans-serif;fill:{MUTED}}}.lb.hi{{font-weight:700;font-size:34px;fill:{INK}}}</style>'
           f'{grid}<line x1="{L}" x2="{L}" y1="{T - 10}" y2="{H - B}" stroke="{INK}" stroke-width="2"/>'
           f'<line x1="{L}" x2="{W - Rr}" y1="{H - B}" y2="{H - B}" stroke="{INK}" stroke-width="2"/>{ticks}'
           f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="2"/>{dots}{labs}'
           f'<text x="{W - Rr}" y="{H - B - 14}" text-anchor="end" class="ax">COST PER TASK, LOG SCALE &#8594;</text></svg>')
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:70px;top:420px">{svg}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return CONTENT_CAM, html


def vals_rows(ids, data="assets/recap/vals_index.json"):
    ms = vals_models(data)
    def dur(s):  # rounded like vals.ai: "1h 25m" / "43m 42s"
        s = round(s)
        return f"{s // 3600}h {round(s % 3600 / 60):02d}m" if s >= 3600 else f"{s // 60}m {s % 60:02d}s"
    return [[VALS_NAMES[i], f'{ms[i]["accuracy"]:.1f}%', f'${ms[i]["cost_per_test"]:.2f}', f'{ms[i]["tokens_per_test"] / 1e6:.1f}M',
             dur(ms[i]["latency_s"])] for i in ids]


LABS = {"Anthropic": "Anthropic", "OpenAI": "OpenAI", "Google DeepMind": "Google", "Google": "Google",
        "Google DeepMind,Google": "Google", "Meta AI": "Meta"}


def eci_rows(csv="assets/recap/eci_scores.csv"):
    import csv as _csv
    rows = [r for r in _csv.DictReader((ROOT / csv).open(encoding="utf-8")) if r["eci"] and r["date"]]
    for r in rows:
        r["lab"], r["v"] = LABS.get(r["Organization"]), float(r["eci"])
    return sorted(rows, key=lambda r: r["date"])


def _chart_frame(W, H, html_chart, question, note, cat="Discussion", top=330):
    return (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1500px">{eyebrow(cat)}'
            f'<h2 style="font-size:64px;line-height:1.02;margin-top:16px">{question}</h2></div>'
            f'<div class="abs" style="left:120px;top:{top}px">{html_chart}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')


def _x_axis(X, H, B, L, W, ticks):
    return "".join(f'<text x="{X(d):.1f}" y="{H - 12}" text-anchor="middle" class="ax">{lab}</text>'
                   f'<line x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{H - B}" y2="{H - B + 8}" stroke="{INK}" stroke-width="2"/>'
                   for d, lab in ticks) + \
        f'<line x1="{L}" x2="{W}" y1="{H - B}" y2="{H - B}" stroke="{INK}" stroke-width="2"/>'


_STYLE = (f'<style>.ax{{font:400 20px "IBM Plex Mono",monospace;fill:{MUTED};letter-spacing:.04em}}'
          f'.lb{{font:700 30px Archivo,sans-serif;fill:{INK}}}.lb.m{{fill:{MUTED}}}'
          f'.sm{{font:500 22px Archivo,sans-serif;fill:{MUTED}}}</style>')


def l_cadence(ed, question="", since="2025-11-10", until="2026-11-10", bands=(), note="",
              labs=("Anthropic", "OpenAI", "Google", "Meta"), csv="assets/recap/eci_scores.csv", ticks=YEAR_TICKS):
    """Release cadence: one row per lab, a dot per model release (Epoch's list); filled ink = new best of that lab,
    hollow = any other release. bands: [(from, to, label)] shaded date ranges where several labs shipped at once."""
    from datetime import date
    rows = eci_rows(csv)
    W, H, L, Rr, B, row = CONTENT_RIGHT - 120, 560, 170, 250, 50, 118  # the counts on the right end at CONTENT_RIGHT
    d0, d1 = date.fromisoformat(since), date.fromisoformat(until)
    X = lambda d: L + (date.fromisoformat(d) - d0).days / (d1 - d0).days * (W - L - Rr)
    out = ""
    for f, t, lab, anchor in bands:
        out += (f'<rect x="{X(f) - 8:.1f}" y="0" width="{X(t) - X(f) + 16:.1f}" height="{H - B}" fill="#E4E0D7" rx="6"/>'
                f'<text x="{X(f) - 18 if anchor == "end" else X(t) + 18:.1f}" y="24" text-anchor="{anchor}" class="sm">{lab}</text>')
    for k, lab in enumerate(labs):
        y = 50 + row * k + row / 2
        best, n, rec = max((r["v"] for r in rows if r["lab"] == lab and r["date"] < since), default=0), 0, 0
        out += (f'<line x1="{L}" x2="{W - Rr + 20}" y1="{y:.1f}" y2="{y:.1f}" stroke="#D9D5CC" stroke-width="1"/>'
                f'<text x="0" y="{y + 10:.1f}" class="lb">{lab}</text>')
        for r in rows:
            if r["lab"] != lab:
                continue
            if since <= r["date"] <= until:
                n += 1
                new = r["v"] > best
                rec += new
                out += (f'<circle cx="{X(r["date"]):.1f}" cy="{y:.1f}" r="{11 if new else 8}" '
                        + (f'fill="{INK}"/>' if new else f'fill="#F5F3EE" stroke="{MUTED}" stroke-width="3"/>'))
            best = max(best, r["v"])
        out += (f'<text x="{W - Rr + 50}" y="{y + 2:.1f}" class="lb" style="font-size:28px">{n} releases</text>'
                f'<text x="{W - Rr + 50}" y="{y + 30:.1f}" class="sm">{rec} new lab bests</text>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible;display:block">{_STYLE}'
           f'{out}{_x_axis(X, H, B, L, W - Rr + 20, ticks)}</svg>')
    return CONTENT_CAM, _chart_frame(W, H, svg, question, note)


def l_labs(ed, question="", since="2025-11-10", until="2026-11-10", note="", ymin=130, ymax=178, top=330,
           labs=(("Anthropic", 5, None), ("OpenAI", 5, "12 7"), ("Google", 3, None), ("Meta", 3, "12 7")),
           csv="assets/recap/eci_scores.csv", ticks=YEAR_TICKS):
    """Each lab's best Epoch Capabilities Index score so far, as a step line per lab; labelled at the right end with
    the gap to the leader. labs: (name, stroke width, dash) - ink for the first two, muted for the rest."""
    from datetime import date
    rows = eci_rows(csv)
    W, H, L, T, Rr, B = CONTENT_RIGHT - 120, 560 - (top - 330), 70, 10, 330, 50  # end labels stop at CONTENT_RIGHT
    d0, d1 = date.fromisoformat(since), date.fromisoformat(until)
    X = lambda d: L + (date.fromisoformat(d) - d0).days / (d1 - d0).days * (W - L - Rr)
    Y = lambda v: T + (ymax - v) / (ymax - ymin) * (H - T - B)
    grid = "".join(f'<line x1="{L}" x2="{W - Rr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#D9D5CC" stroke-width="1"/>'
                   f'<text x="{L - 16}" y="{Y(v) + 7:.1f}" text-anchor="end" class="ax">{v}</text>' for v in range(ymin, ymax + 1, 10))
    ends, out = {}, ""
    for k, (lab, sw, dash) in enumerate(labs):
        best = max((r["v"] for r in rows if r["lab"] == lab and r["date"] < since), default=None)
        pts = [(since, best)] if best else []
        for r in rows:
            if r["lab"] == lab and since <= r["date"] <= until and (best is None or r["v"] > best):
                best = r["v"]; pts.append((r["date"], best))
        d = f"M{X(pts[0][0]):.1f},{Y(max(pts[0][1], ymin)):.1f}"
        for (_, v0), (dt, v) in zip(pts, pts[1:]):
            d += f" L{X(dt):.1f},{Y(max(v0, ymin)):.1f} L{X(dt):.1f},{Y(v):.1f}"
        d += f" L{W - Rr:.1f},{Y(pts[-1][1]):.1f}"
        col = INK if k < 2 else MUTED
        out += (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"'
                + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')
        ends[lab] = (pts[-1][1], col)
    lead = max(v for v, _ in ends.values())
    ys = sorted(((v, lab) for lab, (v, _) in ends.items()), reverse=True)
    last = -1e9
    for v, lab in ys:  # push end labels apart so they never overlap
        y = max(Y(v) + 10, last + 40)
        last = y
        gap = "#1" if v == lead else f"&#8722;{lead - v:.0f}"
        out += (f'<text x="{W - Rr + 24}" y="{y:.1f}" class="lb{" m" if ends[lab][1] == MUTED else ""}">{lab}</text>'
                f'<text x="{W - Rr + 200}" y="{y:.1f}" class="lb{" m" if ends[lab][1] == MUTED else ""}" '
                f'style="font-weight:500">{v:.0f} <tspan class="sm">{gap}</tspan></text>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible;display:block">{_STYLE}{grid}'
           f'<line x1="{L}" x2="{L}" y1="0" y2="{H - B}" stroke="{INK}" stroke-width="2"/>{out}{_x_axis(X, H, B, L, W - Rr, ticks)}</svg>')
    return CONTENT_CAM, _chart_frame(W, H, svg, question, note, top=top)


def l_timeline(ed, cat="Releases", head="", model=None, lanes=(), since="2026-10-01", until="2026-11-12",
               ticks=(), today=None, note="", row=92, top=300, cam=CONTENT_CAM):
    """Swimlane timeline: one row per lab, one marker per release, labelled directly.
    lanes: [(lab, [(date, label, kind), ...])], kind: "pub" (ink dot, everyone can use it), "open" (ink diamond, open
    weights), "gated" (hollow, selected customers only), "teaser" (dashed hollow, announced only).
    Labels go above the marker, or below when they would collide with the previous label above."""
    from datetime import date
    W, L, Rr, T, B = CONTENT_RIGHT - 120, 190, 40, 30, 50
    H = T + row * len(lanes) + B
    d0, d1 = date.fromisoformat(since), date.fromisoformat(until)
    X = lambda d: L + (date.fromisoformat(d) - d0).days / (d1 - d0).days * (W - L - Rr)
    width = lambda s: len(re.sub(r"&#?\w+;", "x", s)) * 11.5
    out = ""
    for d, lab in ticks:
        out += (f'<line x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{T - 10}" y2="{H - B}" stroke="#E4E0D7" stroke-width="1"/>'
                f'<text x="{X(d):.1f}" y="{H - 12}" text-anchor="middle" class="ax">{lab}</text>')
    if today:
        out += (f'<line x1="{X(today):.1f}" x2="{X(today):.1f}" y1="{T - 20}" y2="{H - B}" stroke="{INK}" stroke-width="2" '
                f'stroke-dasharray="6 6"/><text x="{X(today):.1f}" y="{T - 28}" text-anchor="middle" class="ax">TODAY</text>')
    for k, (lab, evs) in enumerate(lanes):
        y = T + row * k + row / 2
        out += (f'<line x1="{L}" x2="{W - Rr}" y1="{y:.1f}" y2="{y:.1f}" stroke="#D9D5CC" stroke-width="1"/>'
                f'<text x="0" y="{y + 10:.1f}" class="lb">{lab}</text>')
        last = {"up": [], "down": []}
        for d, text, kind in sorted(evs):
            x, w = X(d), width(text)
            edge = X(today) - 6 if today else W - Rr  # a label never crosses the TODAY line or the plot edge
            anchor, x0 = ("end", x - 14 - w) if x + w / 2 > edge else ("middle", x - w / 2)
            free = lambda sd: all(x0 > b + 16 or x0 + w < a - 16 for a, b in last[sd])
            side = "up" if free("up") else "down"
            last[side].append((x0, x0 + w))
            ty = y - 22 if side == "up" else y + 40
            on = kind in ("pub", "open")
            if kind == "open":
                out += (f'<rect x="{x - 9:.1f}" y="{y - 9:.1f}" width="18" height="18" fill="{INK}" stroke="#F5F3EE" '
                        f'stroke-width="3" transform="rotate(45 {x:.1f} {y:.1f})"/>')
            else:
                out += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{10 if on else 8}" '
                        + (f'fill="{INK}" stroke="#F5F3EE" stroke-width="3"/>' if on else
                           f'fill="#F5F3EE" stroke="{MUTED}" stroke-width="3"' + (' stroke-dasharray="4 4"' if kind == "teaser" else "") + '/>'))
            out += f'<text x="{x - 14 if anchor == "end" else x:.1f}" y="{ty:.1f}" text-anchor="{anchor}" class="ev{"" if on else " m"}">{text}</text>'
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible;display:block">'
           f'<style>.ax{{font:400 19px "IBM Plex Mono",monospace;fill:{MUTED};letter-spacing:.04em}}'
           f'.lb{{font:700 30px Archivo,sans-serif;fill:{INK}}}.ev{{font:600 22px Archivo,sans-serif;fill:{INK}}}'
           f'.ev.m{{font-weight:500;fill:{MUTED}}}</style>{out}'
           f'<line x1="{L}" x2="{W - Rr}" y1="{H - B}" y2="{H - B}" stroke="{INK}" stroke-width="2"/></svg>')
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:120px;top:{top}px">{svg}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return cam, html


def l_ranges(ed, cat="", model=None, head="", ymin=0.8, ymax=2.2, yticks=(), fmt="${:.1f}T", points=(), events=(),
             note="", top=430, H=470):
    """A number over time as ranges, one column per data point (dates are labels, not a linear axis, so a busy week
    still gets room). points = [(date label, low, high, value label, source, kind)], kind "filed"/"round" (ink) or
    "talk" (muted, reported investor talk): a bar from low to high, a dot when low == high, a thin line joins the
    midpoints, value + source above. events = [(position between columns, e.g. 4.5, label, row)]: dashed lines."""
    W, L, Rr, T, B = CONTENT_RIGHT - 120, 90, 10, 80, 50
    n = len(points)
    X = lambda i: L + (i + .5) * (W - L - Rr) / n
    Y = lambda v: T + (ymax - v) / (ymax - ymin) * (H - T - B)
    out = "".join(f'<line x1="{L}" x2="{W - Rr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#D9D5CC" stroke-width="1"/>'
                  f'<text x="{L - 14}" y="{Y(v) + 7:.1f}" text-anchor="end" class="ax">{fmt.format(v)}</text>' for v in yticks)
    for pos, lab, row in events:
        out += (f'<line x1="{X(pos):.1f}" x2="{X(pos):.1f}" y1="{T - 30 - 26 * row}" y2="{H - B}" stroke="{MUTED}" '
                f'stroke-width="1.5" stroke-dasharray="5 6"/><text x="{X(pos) + 8:.1f}" y="{T - 36 - 26 * row}" class="ev">{lab}</text>')
    out += (f'<polyline points="{" ".join(f"{X(i):.1f},{Y((p[1] + p[2]) / 2):.1f}" for i, p in enumerate(points))}" '
            f'fill="none" stroke="#C9C5BB" stroke-width="2"/>')
    for i, (d, lo, hi, val, src, kind) in enumerate(points):
        x, on = X(i), kind in ("filed", "round")
        col = INK if on else MUTED
        if hi > lo:
            out += (f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(hi):.1f}" y2="{Y(lo):.1f}" stroke="{col}" stroke-width="12" '
                    f'stroke-linecap="round"/>')
        else:
            out += (f'<circle cx="{x:.1f}" cy="{Y(lo):.1f}" r="10" '
                    + (f'fill="#F5F3EE" stroke="{INK}" stroke-width="4"/>' if kind == "round" else f'fill="{col}"/>'))
        out += (f'<text x="{x:.1f}" y="{Y(hi) - 46:.1f}" text-anchor="middle" class="lb{"" if on else " m"}">{val}</text>'
                f'<text x="{x:.1f}" y="{Y(hi) - 22:.1f}" text-anchor="middle" class="ev">{src}</text>'
                f'<text x="{x:.1f}" y="{H - 14}" text-anchor="middle" class="ax">{d}</text>'
                f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{H - B}" y2="{H - B + 8}" stroke="{INK}" stroke-width="2"/>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible;display:block">'
           f'<style>.ax{{font:400 19px "IBM Plex Mono",monospace;fill:{MUTED};letter-spacing:.04em}}'
           f'.lb{{font:700 28px Archivo,sans-serif;fill:{INK}}}.lb.m{{font-weight:500;fill:{MUTED}}}'
           f'.ev{{font:500 18px "IBM Plex Mono",monospace;fill:{MUTED};letter-spacing:.02em}}</style>{out}'
           f'<line x1="{L}" x2="{L}" y1="{T - 10}" y2="{H - B}" stroke="{INK}" stroke-width="2"/>'
           f'<line x1="{L}" x2="{W - Rr}" y1="{H - B}" y2="{H - B}" stroke="{INK}" stroke-width="2"/></svg>')
    title = (model_h(model) + subline(head)) if model else f'<h2 style="font-size:{TITLE_PX}px;margin-top:16px">{head}</h2>'
    html = (f'<div class="abs" style="left:120px;top:{HEAD_TOP}px;width:1300px">{eyebrow(cat)}{title}</div>'
            f'<div class="abs" style="left:120px;top:{top}px">{svg}</div>'
            f'<div class="abs mono" style="left:120px;bottom:{CORNER + 4}px;width:1380px;font-size:19px;line-height:1.3;'
            f'letter-spacing:.04em">{note}</div>')
    return CONTENT_CAM, html


# ------------------------------------------------------------------ show & tell: a looser frame for people's own content
# A show & tell slide is a header (SHOW & TELL + speaker, then the talk's category big, top left; WAISS #N, date and
# slide number top right) over one rounded "stage" that holds whatever the speaker brings: a logo, screenshots, a tweet,
# a demo. Every talk brings one or two colours of its own (TH_*: a, b), used sparingly: a faint glow on the stage,
# numbers, chips, the block behind a photo or tweet. No blob in show & tell. The stage is light or ink.
# st_frame() is the frame alone (body = any HTML in a 1760 x 770 box); the st_* layouts below are common fillings.
ST_X, ST_TOP, ST_BOTTOM = 80, 230, 80
ST_W, ST_H = 1920 - 2 * ST_X, 1080 - ST_TOP - ST_BOTTOM  # 1760 x 770
ST_CAM = (0.19, 1.6, 0.3, 40)  # no blob in show & tell: it leaves the slide to the right
CREAM = "#F5F3EE"
TH_DEFAULT = dict(a="#FF5C8A", b="#7C6BFF")


def rgba(hex_, alpha):
    h = hex_.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alpha})"


def st_frame(cat, body, th=TH_DEFAULT, tone="light", pad=72, speaker="Peter Wimberger", center=False):
    a, b = th["a"], th["b"]
    bg, fg = {
        "light": (f"radial-gradient(900px 620px at 100% 0%,{rgba(b, .12)},transparent 70%),"
                  f"radial-gradient(800px 560px at 0% 100%,{rgba(a, .12)},transparent 70%),{TILE_BG}", INK),
        "ink": (f"radial-gradient(900px 620px at 100% 0%,{rgba(b, .12)},transparent 70%),"
                f"radial-gradient(800px 560px at 0% 100%,{rgba(a, .12)},transparent 70%),{INK}", CREAM),
        "accent": (f"linear-gradient(120deg,{a},{b})", INK),
    }[tone]
    lay = "display:flex;align-items:center;justify-content:center;" if center else ""
    dots = "".join(f'<span style="width:16px;height:16px;border-radius:50%;background:{c};outline:2px solid {INK}"></span>'
                   for c in (a, b))
    html = (f'<div class="abs" style="left:{ST_X}px;top:58px"><div class="mono" style="font-size:22px;display:flex;'
            f'align-items:center;gap:12px"><span style="display:flex;gap:6px">{dots}</span>Show &amp; Tell'
            f'{" &#183; " + speaker if speaker else ""}</div>'
            f'<h2 style="font-size:96px;margin-top:14px;white-space:nowrap">{cat}</h2></div>'
            f'<div class="abs stage" style="left:{ST_X}px;top:{ST_TOP}px;width:{ST_W}px;height:{ST_H}px;'
            f'padding:{pad}px;background:{bg};color:{fg};{lay}">{body}</div>')
    return ST_CAM, html


def st_ph(label, w="100%", h="100%", dark=False, extra=""):
    """Dashed placeholder box for an image / screenshot that is not there yet."""
    c = "rgba(245,243,238,.55)" if dark else MUTED
    return (f'<div style="width:{w};height:{h};border:2px dashed {c};border-radius:24px;display:flex;align-items:center;'
            f'justify-content:center;{extra}"><span class="mono" style="font-size:22px;color:{c}">{label}</span></div>')


def img_uri(src):
    ext = src.rsplit(".", 1)[-1]
    return data_uri(src, {"jpg": "image/jpeg", "svg": "image/svg+xml"}.get(ext, f"image/{ext}"))


def st_img(src, w="100%", h="100%", fit="contain", extra=""):
    if not src:
        return st_ph("[Image]", w, h, extra=extra)
    return f'<img src="{img_uri(src)}" alt="" style="width:{w};height:{h};object-fit:{fit};display:block;{extra}">'


def chip(text, bg, fg=INK, size=26):
    return (f'<span style="display:inline-block;background:{bg};color:{fg};font-family:\'IBM Plex Mono\',monospace;'
            f'font-size:{size}px;letter-spacing:.04em;padding:10px 20px;border-radius:999px;outline:2px solid {INK}">{text}</span>')


def st_cover(ed, cat="[Category]", th=TH_DEFAULT, logo=None, name="[Tool]", tag="[One line: what it is]", url="", hero=None):
    """Talk opener. logo: square logo left of the name, glowing in the talk's colours. hero: a wide picture instead,
    filling the stage, the name set on its dark left half."""
    if hero:
        body = (f'<div style="position:absolute;inset:0;background:url({img_uri(hero)}) right center/cover"></div>'
                f'<div style="position:absolute;inset:0;background:linear-gradient(90deg,{INK} 18%,{rgba(INK, .85)} 42%,transparent 72%)"></div>'
                f'<div style="position:relative;max-width:900px;color:{CREAM}">'
                f'<h2 style="font-size:200px;line-height:.9">{name}</h2>'
                f'<div style="font-size:44px;font-weight:600;line-height:1.2;margin-top:36px">{tag}</div>'
                + (f'<div style="margin-top:34px">{chip(url, th["a"])}</div>' if url else "") + '</div>')
        return _hero_frame(cat, body, th)
    glow = f'box-shadow:0 0 0 14px {rgba(th["a"], .35)},0 30px 120px {rgba(th["b"], .75)};'
    body = (f'<div style="display:flex;align-items:center;gap:84px">'
            f'<div style="width:300px;height:300px;flex:none;border-radius:44px;transform:rotate(-5deg);{glow}overflow:hidden">'
            f'{st_img(logo) if logo else st_ph("[Logo]")}</div>'
            f'<div><h2 style="font-size:190px;line-height:.9">{name}</h2>'
            f'<div style="font-size:44px;font-weight:600;margin-top:34px">{tag}</div>'
            + (f'<div style="margin-top:30px">{chip(url, th["a"])}</div>' if url else "")
            + '</div></div>')
    return st_frame(cat, body, th, center=True)


def _hero_frame(cat, body, th):
    cam, html = st_frame(cat, body, th, tone="ink", pad=96)
    return cam, html.replace("padding:96px;", "padding:96px;display:flex;align-items:center;", 1)


def _hand(stroke):
    return (f'<svg viewBox="0 0 24 24" width="92" height="92" fill="none" stroke="{stroke}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round"><path d="M18 11V6a2 2 0 0 0-4 0v5"/>'
            f'<path d="M14 10V4a2 2 0 0 0-4 0v6"/><path d="M10 10.5V6a2 2 0 0 0-4 0v8"/>'
            f'<path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>')


def st_poll(ed, cat="[Category]", th=TH_DEFAULT, qs=("[Who uses it?]", "[Who has heard of it?]")):
    """Show of hands: one big question per row, a raised hand on a coloured disc in front."""
    cols = (th["a"],)
    rows = "".join(f'<div style="display:flex;align-items:center;gap:56px;padding:44px 0;'
                   f'{"border-top:2px solid " + INK if k else ""}">'
                   f'<div style="width:160px;height:160px;flex:none;border-radius:50%;background:{cols[k % len(cols)]};'
                   f'outline:2px solid {INK};outline-offset:8px;display:flex;align-items:center;justify-content:center;'
                   f'">{_hand(INK)}</div>'
                   f'<h2 style="font-size:110px">{q}</h2></div>' for k, q in enumerate(qs))
    return st_frame(cat, f'<div style="width:100%">{rows}</div>', th, pad=96, center=True)


def st_what(ed, cat="[Category]", th=TH_DEFAULT, term="[What it is, in a few words]", lead="[One sentence that explains it]",
            facts=(("[Key]", "[Value]"),) * 4, picks=(("[Feature]", "[Why it matters to me]"),) * 3,
            picks_label="Why I use it", term_px=76):
    """What the thing is: term + one sentence, a few hard facts (left), and the speaker's own picks (right, cards in the
    talk's colours)."""
    fx = "".join(f'<div style="display:flex;gap:28px;border-top:1px solid {MUTED};padding:15px 0">'
                 f'<span class="mono" style="font-size:20px;width:180px;flex:none;padding-top:6px">{k}</span>'
                 f'<span style="font-size:29px;font-weight:500;line-height:1.25">{v}</span></div>' for k, v in facts)
    looks = ((TILE_BG, INK, th["a"]),) * 3
    pk = "".join(f'<div style="background:{bg};color:{fg};border-radius:26px;padding:24px 32px;display:flex;gap:26px;'
                 f'align-items:flex-start;outline:2px solid {INK}">'
                 f'<span style="font-family:\'Tektur\',sans-serif;font-weight:800;font-size:54px;line-height:1;color:{num}">'
                 f'{k + 1}</span><div><div style="font-size:38px;font-weight:700;line-height:1.1">{t}</div>'
                 f'<div style="font-size:25px;line-height:1.3;margin-top:8px;opacity:.85">{w}</div></div></div>'
                 for k, ((t, w), (bg, fg, num)) in enumerate(zip(picks, looks)))
    body = (f'<div style="display:grid;grid-template-columns:minmax(0,1fr) 720px;gap:64px;width:100%;height:100%">'
            f'<div><h2 style="font-size:{term_px}px;line-height:1.02">{term}</h2>'
            f'<div style="font-size:32px;line-height:1.3;margin:24px 0 30px">{lead}</div>{fx}</div>'
            f'<div style="display:flex;flex-direction:column;gap:22px;justify-content:center">'
            f'<div class="eyebrow" style="font-size:22px">{picks_label}</div>{pk}</div></div>')
    return st_frame(cat, body, th)


def company_logo(name, size=44):
    """Company logo from assets/logo/companies/ (simple-icons / lobe-icons), in its brand colour (BRAND), else ink."""
    path = f"assets/logo/companies/{name}.svg"
    fill = BRAND.get(name, INK) if b'role="img"' in (ROOT / path).read_bytes() else None  # simple-icons carry no fill
    return (f'<img src="{data_uri(path, "image/svg+xml", fill)}" alt="{name}" title="{name}" '
            f'style="width:{size}px;height:{size}px;display:block">')


def st_person(ed, cat="[Category]", th=TH_DEFAULT, name="[Name]", photo=None, role="[@handle]", facts=("[Fact]",) * 4,
              tweet=None):
    """Who's behind it: photo (on a disc in the talk's colour), name, a few facts; one tweet card on the right
    (tweet=dict of tweet_card() arguments, False: none). A fact is a string, or (logos, text): company logos
    (names from assets/logo/companies/) instead of company names, then a short text."""
    av = (f'<div style="position:relative;width:210px;height:210px;flex:none">'
          f'<div style="position:absolute;inset:0;border-radius:50%;background:{th["a"]};'
          f'transform:translate(16px,14px);outline:2px solid {INK}"></div>'
          f'<div style="position:absolute;inset:0;border-radius:50%;overflow:hidden;outline:2px solid {INK}">'
          + (st_img(photo, fit="cover") if photo else st_ph("[Photo]", extra="border-radius:50%")) + '</div></div>')
    def fact(f):
        logos, text = f if isinstance(f, tuple) else ((), f)
        lead = ("".join(company_logo(n) for n in logos) if logos else
                f'<span style="width:14px;height:14px;flex:none;border-radius:50%;background:{th["a"]};outline:2px solid {INK}">'
                f'</span>')
        return (f'<div style="display:flex;gap:22px;align-items:center;border-top:1px solid {MUTED};padding:13px 0;'
                f'min-height:72px"><span style="display:flex;gap:16px;align-items:center;flex:none">{lead}</span>'
                f'<span style="font-size:31px;font-weight:500;line-height:1.25">{text}</span></div>')
    fx = "".join(fact(f) for f in facts)
    tw = ""
    if tweet is not False:
        card = tweet_card(**{**dict(name=name, handle=role, text="[The tweet]", width=760, size=36), **(tweet or {})})
        tw = (f'<div style="position:relative;flex:none">'
              f'<div style="position:absolute;inset:-10px;border-radius:46px;background:{th["a"]};'
              f'transform:translate(18px,18px);outline:2px solid {INK}"></div><div style="position:relative">{card}</div></div>')
    body = (f'<div style="display:flex;gap:72px;width:100%;height:100%;align-items:center">'
            f'<div style="flex:1;min-width:0"><div style="display:flex;gap:52px;align-items:center;margin-bottom:30px">{av}'
            f'<div><h2 style="font-size:84px;white-space:nowrap">{name}</h2>'
            f'<div style="margin-top:16px">{chip(role, TILE_BG, size=22)}</div></div></div>{fx}</div>{tw}</div>')
    return st_frame(cat, body, th)


def st_shots(ed, cat="[Category]", th=TH_DEFAULT, shots=(("", "[Caption]"),), tone="ink"):
    """1-3 screenshots side by side on the stage, each with a short caption below."""
    dark = tone == "ink"
    cells = "".join(f'<figure style="margin:0;display:flex;flex-direction:column;gap:22px;min-width:0;height:100%">'
                    f'<div style="flex:1;min-height:0;display:flex;align-items:center;justify-content:center">'
                    + (st_img(src, "auto", "auto", extra=f"max-width:100%;max-height:100%;border-radius:14px;"
                                                      f"box-shadow:0 20px 70px {rgba(th['b'], .45)}") if src
                       else st_ph("[Screenshot]", dark=dark))
                    + f'</div><figcaption style="text-align:center">{chip(cap, th["a"], size=22)}'
                      f'</figcaption></figure>' for k, (src, cap) in enumerate(shots))
    body = (f'<div style="display:grid;grid-template-columns:repeat({len(shots)},minmax(0,1fr));grid-template-rows:minmax(0,1fr);gap:48px;'
            f'width:100%;height:100%">{cells}</div>')
    return st_frame(cat, body, th, tone=tone, pad=40)


def st_demo(ed, cat="[Category]", th=TH_DEFAULT, text="Live demo"):
    """Ink stage, the title, nothing else."""
    return st_frame(cat, f'<h2 style="font-size:230px;line-height:.9;text-align:center">{text}</h2>', th, tone="ink",
                    center=True)


def st_split(ed, cat="[Category]", th=TH_DEFAULT, title="[Concept]", sub="[One line]", left="", right="",
             left_label="[Before]", right_label="[After]", foot=""):
    """Concept slide: title + line on top, two panes below (code | diagram, before | after, problem | fix), an optional
    foot line under them."""
    pane = lambda lab, inner, dark, col: (
        f'<div style="display:flex;flex-direction:column;gap:14px;min-width:0;height:100%">'
        f'<div>{chip(lab, col, size=20)}</div>'
        f'<div style="flex:1;min-height:0;border-radius:26px;padding:30px 38px;outline:2px solid {INK};'
        f'background:{INK if dark else rgba(col, .16)};color:{CREAM if dark else INK};overflow:hidden">'
        f'{inner or st_ph("[Code / diagram]", dark=dark)}</div></div>')
    body = (f'<div style="display:flex;flex-direction:column;width:100%;height:100%">'
            f'<h2 style="font-size:76px">{title}</h2>'
            f'<div style="font-size:32px;margin:18px 0 28px">{sub}</div>'
            f'<div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:minmax(0,1fr);gap:48px">'
            f'{pane(left_label, left, True, th["a"])}{pane(right_label, right, False, th["b"])}</div>{foot}</div>')
    return st_frame(cat, body, th, pad=60)


def st_tweet(ed, cat="[Category]", th=TH_DEFAULT, **card_kw):
    """One tweet, big, in the middle of the stage, on an offset block in the talk's colour."""
    card = tweet_card(**{**dict(name="[Name]", handle="[@handle]", text="[The tweet]", width=1180, size=64), **card_kw})
    body = (f'<div style="position:relative"><div style="position:absolute;inset:-10px;border-radius:46px;background:{th["a"]};'
            f'transform:translate(22px,22px);outline:2px solid {INK}"></div><div style="position:relative">{card}</div></div>')
    return st_frame(cat, body, th, center=True)


def sticker(fn, img, left, top, width, rot=-8):
    """Wrap a layout: put an image on top of it like a sticker (slight tilt, soft shadow, crisp pixels)."""
    def wrapped(ed, **kw):
        cam, html = fn(ed, **kw)
        src = data_uri(img, "image/" + img.rsplit(".", 1)[-1].replace("jpg", "jpeg"))
        return cam, html + (f'<img class="abs" src="{src}" alt="" style="left:{left}px;top:{top}px;width:{width}px;'
                            f'transform:rotate({rot}deg);image-rendering:pixelated;'
                            f'filter:drop-shadow(0 10px 14px rgba(0,0,0,.22))">')
    return wrapped


# ----------------------------------------------------------------- master deck: every layout once, with [placeholders]
_PH_ROWS = [("[Model A]", 70), ("[Model B]", 62), ("[Model C]", 55), ("[Model D]", 41)]
MASTER = [
    ("orga", l_orga), ("agenda", l_agenda), ("website", l_website),
    ("story", l_story),
    ("tweet", l_tweet), ("tweets", l_tweets), ("tweet-media", l_tweet_media),
    ("tweet-video", partial(l_tweet_video, model="[Model]", head="[One-line claim]")),
    ("drei-spalten", l_drei), ("zahl", l_zahl),
    ("text", partial(l_text, cat="Takeaways", head="[What to do with this month]",
                     items=[("[Lead]", "[the rest of the point, one or two lines]")] * 4)),
    ("text-absatz", partial(l_text, cat="Term of the month", model="[Term]", head="[The term in one line]",
                            text="[A short paragraph: where the term comes from, what it means, and one example "
                                 "people in the room will recognise.]", note="[Source]")),
    ("bench", partial(l_bench, model="[Model]", head="[One-line claim]", note="[What is measured. Source]",
                      panels=[("[Benchmark]", "[What it tests]", _PH_ROWS)] * 3)),
    ("table", partial(l_table, model="[Model]", head="[One-line claim]", note="[Source]", strong=("[Model A]",),
                      cols=[("MODEL", 340, "left"), ("LAB", 200, "left"), ("[VALUE]", 200, "right"), ("[VALUE]", 200, "right")],
                      rows=[[m, "[Lab]", f"{v}", f"${v / 10:.2f}"] for m, v in _PH_ROWS])),
    ("eci", partial(l_eci, model="[Model]", head="[One-line claim]", label={"Claude Fable 5.2": None},
                    note="[What the chart shows. Source: epoch.ai/eci]")),
    ("pareto", partial(l_pareto, model="[Model]", head="[One-line claim]",
                       label={"anthropic/claude-fable-5-2": (24, -14, "start")}, note="[Source: vals.ai]")),
    ("timeline", partial(l_timeline, head="[Headline]", today="2026-11-10", note="[Legend. Sources]",
                         ticks=(("2026-10-01", "1 OCT"), ("2026-10-15", "15 OCT"), ("2026-11-01", "1 NOV")),
                         lanes=(("[Lab A]", (("2026-10-07", "[Model]", "pub"), ("2026-11-02", "[Model]", "gated"))),
                                ("[Lab B]", (("2026-10-15", "[Model]", "open"), ("2026-11-06", "[Model]", "teaser"))),
                                ("[Lab C]", (("2026-10-24", "[Model]", "pub"),))))),
    ("cadence", partial(l_cadence, question="[Question for the room?]", note="[Source: epoch.ai/eci]")),
    ("labs", partial(l_labs, question="[Question for the room?]", note="[Source: epoch.ai/eci]")),
    ("talk", l_talk), ("statement", l_statement), ("frage", l_frage), ("tierlist", l_fullscreen),
    ("st-cover", st_cover), ("st-poll", st_poll), ("st-what", st_what), ("st-person", st_person), ("st-shots", st_shots),
    ("st-split", st_split), ("st-tweet", st_tweet), ("st-demo", st_demo), ("ende", l_ende),
]

# the master deck's edition: placeholders only, nothing from a real edition except the permanent links
MASTER_ED = {"edition": "#N", "datum": "[DD.MM.YYYY]", "zeit": "[18:00]", "ort": "[VENUE]", "wifi": False}


def title_slide(ed):
    """Slide 1 comes from the canvas source (Main.dc.html) minus its own blob; the top line is smaller
    and carries the Telos Circle logo on the right, all three lines share the same left edge."""
    vals = dict(R.DEFAULTS, edition=ed["edition"], datum=f'{ed["datum"]} · {ed["zeit"]}', ort=ed["ort"])
    page = R.render("Main.dc.html", 1920, 1080, vals)
    body = re.search(r"<body[^>]*>(.*?)<script>\nconst PRESETS", page, re.S).group(1)
    body, n = re.subn(r'<div style="position: absolute; left: 0; top: 0; width: 1920px; height: 1080px">\s*'
                      r'<canvas class="blob".*?</canvas>\s*</div>', "", body, flags=re.S)
    assert n == 1, "blob wrapper not found in Main.dc.html"
    body = body.replace("background: #F5F3EE", "background: transparent")
    header = (f'<div style="position:absolute;left:120px;right:120px;top:100px;display:flex;justify-content:space-between;'
              f'align-items:center">{R.txt("WIENER AI SOFTWARE STAMMTISCH", 38)}'
              f'{logo("telos-circle-by", "height:40px", cls="")}</div>')
    body, n = re.subn(r'<div style="position: absolute; left: 120px; top: 100px">\s*<div style="display:flex.*?</div>\s*</div>',
                      lambda m: header, body, count=1, flags=re.S)
    assert n == 1, "header not found in Main.dc.html"
    body, n = re.subn(r"left: 100px; top: 300px", f"left: {TITLE_X}px; top: 300px", body, count=1)
    assert n == 1, "WAISS block not found in Main.dc.html"
    return (1.25, 0.55, 0.05, 0), body


TITLE_X = 120  # ink of the W starts exactly at the 120px edge shared with the other two lines


def build(ed, layouts, dest, title):
    MEDIA.clear()
    n = len(layouts) + 1
    secs, names = [], []

    def add(name, cam, html):
        secs.append(f'<section class="slide" data-name="{name}" data-cam="{",".join(map(str, cam))}">{html}</section>')
        names.append(name)

    cam, html = title_slide(ed)
    add("01-titel", cam, html)
    for k, (name, fn) in enumerate(layouts, start=2):
        cam, html = fn(ed)
        base = getattr(fn, "func", fn)
        if base is l_fullscreen:  # no chrome on a full-bleed image
            add(f"{k:02d}-{name}", cam, html)
        elif base.__name__.startswith("st_"):  # show & tell: its own header; edition, date and slide number top right
            add(f"{k:02d}-{name}", cam, html + f'<div class="abs mono" style="right:{CORNER}px;top:{CORNER - 22}px;'
                                                f'font-size:22px">WAISS &#183; {ed["edition"]} &#183; {ed["datum"]}'
                                                f'<span style="margin-left:40px">{k:02d} / {n:02d}</span></div>')
        else:
            add(f"{k:02d}-{name}", cam, html + chrome(k, n, ed, with_logo=name != "orga"))

    tpl = (ROOT / "tools" / "deck-template.html").read_text(encoding="utf-8")
    out = tpl
    for key, val in {"__TITLE__": title, "__FONTS__": FONTS, "__INK__": INK, "__MUTED__": MUTED,
                     "__GRAD__": GRAD, "__SLIDES__": "\n".join(secs), "__BLOB__": json.dumps(blob_shader()), "__TILE__": TILE_BG,
                     "__VARIANT__": str(VARIANT), "__PRESETS__": json.dumps(R.PRESETS)}.items():
        out = out.replace(key, val)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text(out, encoding="utf-8")
    if (dest / "media").exists():
        shutil.rmtree(dest / "media")
    for m in MEDIA:
        (dest / "media").mkdir(exist_ok=True)
        shutil.copy(ROOT / m, dest / "media" / Path(m).name)
    (dest / "meta.json").write_text(json.dumps({"slides": names}), encoding="utf-8")
    print(f"built {dest / 'index.html'} ({n} slides)")


def edition_slides(num):
    """SLIDES from editions/<num>/deck.py."""
    path = ROOT / "editions" / num / "deck.py"
    if not path.exists():
        sys.exit(f'{path} missing: editions/{num}.json has a "deck", so its slides belong there')
    spec = importlib.util.spec_from_file_location(f"edition_{num}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.SLIDES


def main():
    files = sorted((ROOT / "editions").glob("*.json"))
    eds = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in files}
    owner = {"master": "the master deck"}
    for num, ed in eds.items():
        name = ed.get("deck")
        if not name:
            continue
        # tools/render.py and tools/screenshot.js keep an edition's flyers in build/<NNN>/ and exports/<NNN>/, and
        # tools/export-deck.js empties its folder of PNGs first
        # (CI also keeps the rendered decks by that name: exports/deck*)
        if name in owner or not name.startswith("deck"):
            sys.exit(f'editions/{num}.json: "deck": "{name}" ' + (f'is taken by {owner[name]}' if name in owner else
                     'must start with "deck"') + f', use e.g. "deck-{num}"')
        owner[name] = f"editions/{num}.json"
    only = {Path(a).stem for a in sys.argv[1:]}
    if only - set(eds):
        sys.exit(f"no such edition: {', '.join(sorted(only - set(eds)))}")
    for num, ed in eds.items():
        if ed.get("deck") and (not only or num in only):
            build(ed, edition_slides(num), ROOT / "build" / ed["deck"], f'WAISS {ed["edition"]} – Slides')
    links = eds[max(eds)]["links"]
    build(MASTER_ED | {"links": links}, MASTER, ROOT / "build" / "master", "WAISS – Master slides")


if __name__ == "__main__":
    import deck  # the copy the editions import: running main() here would give them a second MEDIA list
    deck.main()
