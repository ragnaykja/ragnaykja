#!/usr/bin/env python3
"""Generates the SVG assets for the profile README.

Concept: "paw-crafted" – a small cartographer's workshop. The hero is a map
sheet with contour lines; the portrait sits under a compass ring while soft
pink clouds part and reveal it. Below come the projects as clickable cards
(one image per project, so each links to its repo), a year of tracks and a
night sky with the wolf at the end.

Project texts live in tools/projects.json; numbers (versions, downloads,
stars) are fetched live.

Run from the repo root:  python3 tools/build_assets.py [username]
"""
import json
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
HERE = Path(__file__).resolve().parent

# ── palette: pastel night with soft pink accents ──────────────────────
NIGHT0, NIGHT1, NIGHT2 = "#120e22", "#1d1734", "#2e2347"
DUSK = "#6a3f6e"
HILL_FAR = "#33284f"
INK, MUTED = "#fdf4fa", "#dcc6dc"
PINK, PINK_HI, PINK_DEEP = "#f9a8d4", "#fbcfe8", "#f472b6"   # the signature soft pink
LAVENDER, VIOLET, PEACH = "#c4b5fd", "#a78bfa", "#fdc2a8"
ACCENT = "#c94690"                # mid-tone pink: readable on GitHub light *and* dark
PLATFORM_COLORS = {"Foundry VTT": PEACH, "Obsidian": LAVENDER}

SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,'Book Antiqua',Georgia,serif"
SANS = "Inter,'SF Pro Display',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
BASE_CSS = (f".serif{{font-family:{SERIF}}}.sans{{font-family:{SANS}}}"
            f".display{{font-family:{SANS};font-weight:800}}")

PAW = ('<symbol id="paw" viewBox="-20 -20 40 40"><path filter="url(#rough)" d="M0 0.6 C2.6 0.6 5.2 3.4 8.4 7.6 C11.4 11.4 11.6 15.6 8.2 16.8 C5.6 17.7 3.2 15.9 0 15.9 C-3.2 15.9 -5.6 17.7 -8.2 16.8 C-11.6 15.6 -11.4 11.4 -8.4 7.6 C-5.2 3.4 -2.6 0.6 0 0.6Z M-9.53 -5.00 L-9.06 -3.69 L-8.79 -2.34 L-8.70 -1.07 L-8.77 0.01 L-9.02 0.85 L-9.46 1.42 L-10.12 1.71 L-10.99 1.75 L-12.06 1.56 L-13.27 1.16 L-14.51 0.57 L-15.67 -0.20 L-16.38 -1.32 L-16.83 -2.53 L-16.99 -3.74 L-16.86 -4.88 L-16.43 -5.86 L-15.74 -6.62 L-14.84 -7.10 L-13.78 -7.28 L-12.65 -7.14 L-11.51 -6.69 L-10.44 -5.96Z M-0.89 -11.27 L-1.06 -9.76 L-1.43 -8.30 L-1.93 -7.00 L-2.51 -5.97 L-3.14 -5.27 L-3.84 -4.92 L-4.61 -4.95 L-5.48 -5.34 L-6.42 -6.05 L-7.41 -7.03 L-8.34 -8.21 L-9.11 -9.53 L-9.27 -10.97 L-9.14 -12.38 L-8.73 -13.66 L-8.06 -14.71 L-7.19 -15.46 L-6.16 -15.88 L-5.06 -15.92 L-3.95 -15.58 L-2.92 -14.89 L-2.02 -13.90 L-1.33 -12.66Z M9.11 -9.53 L8.34 -8.21 L7.41 -7.03 L6.42 -6.05 L5.48 -5.34 L4.61 -4.95 L3.84 -4.92 L3.14 -5.27 L2.51 -5.97 L1.93 -7.00 L1.43 -8.30 L1.06 -9.76 L0.89 -11.27 L1.33 -12.66 L2.02 -13.90 L2.92 -14.89 L3.95 -15.58 L5.06 -15.92 L6.16 -15.88 L7.19 -15.46 L8.06 -14.71 L8.73 -13.66 L9.14 -12.38 L9.27 -10.97Z M15.67 -0.20 L14.51 0.57 L13.27 1.16 L12.06 1.56 L10.99 1.75 L10.12 1.71 L9.46 1.42 L9.02 0.85 L8.77 0.01 L8.70 -1.07 L8.79 -2.34 L9.06 -3.69 L9.53 -5.00 L10.44 -5.96 L11.51 -6.69 L12.65 -7.14 L13.78 -7.28 L14.84 -7.10 L15.74 -6.62 L16.43 -5.86 L16.86 -4.88 L16.99 -3.74 L16.83 -2.53 L16.38 -1.32Z"/></symbol>')

ROUGH = ('<filter id="rough" x="-10%" y="-10%" width="120%" height="120%">'
         '<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="4"/>'
         '<feDisplacementMap in="SourceGraphic" scale="1.1"/></filter>')

WOLF = ('<symbol id="wolf" viewBox="0 0 100 100"><path d="'
        'M3 9 Q12 7 20 10 L24 9 L26 0 L30 7 L34 1 L36 11 Q41 16 45 24 '
        'Q48 31 53 38 Q60 50 68 57 Q83 63 83 82 Q89 89 98 82 Q100 97 86 100 '
        'L36 100 Q31 99 35 96 Q37 84 34 70 Q31 56 27 44 Q24 38 21 33 Q18 28 15 23 '
        'L12 19 Q7 17 2 15 Q6 13 9 12 Z"/></symbol>')

ANIM = '''
.s{animation:tw 6s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.8}50%{opacity:.3}}
.veil{animation:drift 40s ease-in-out infinite}.veil2{animation:drift 55s ease-in-out infinite reverse}
@keyframes drift{0%,100%{transform:translateX(0)}50%{transform:translateX(-60px)}}
@media (prefers-reduced-motion:reduce){.s,.veil,.veil2{animation:none}}
'''


# ── helpers ───────────────────────────────────────────────────────────
def mix(a, b, t):
    """Blend two hex colours."""
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{round(int(a[k:k + 2], 16) * (1 - t) + int(b[k:k + 2], 16) * t):02x}" for k in (0, 2, 4))


def text_w(text, size, spacing=0.0, k=.6):
    """Rough text width – enough to size chips."""
    return len(text) * (size * k + spacing)


def pill(x, y, text, color, size=11, fill_op=.14, text_fill=None, pad=14, spacing=2.2, upper=True):
    """Rounded chip; returns (svg, width)."""
    text = text.upper() if upper else text
    w = text_w(text, size, spacing, .66 if upper else .56) + pad * 2
    h = size * 2.3
    return (f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{h / 2:.0f}" fill="{color}" '
            f'fill-opacity="{fill_op}" stroke="{color}" stroke-opacity=".55"/>'
            f'<text x="{x + w / 2:.0f}" y="{y + h / 2 + size * .36:.1f}" text-anchor="middle" class="sans" '
            f'font-size="{size}" font-weight="600" letter-spacing="{spacing if upper else 0}" '
            f'fill="{text_fill or color}">{escape(text)}</text>', w)


def wrap(text, width):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur] if cur else lines


def svg(w, h, body, defs="", css="", label=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(label)}"><defs>{ROUGH}{PAW}{WOLF}{defs}</defs>'
            f'<style>{BASE_CSS}{ANIM}{css}</style>{body}</svg>')


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"  {name:<28} {len(content.encode()) / 1024:6.1f} KB")


def stars(rnd, n, x0, x1, y0, y1, max_r=1.2):
    out = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.choice([.5, .6, .8, 1.0, max_r])
        fill = PINK_HI if rnd.random() < .22 else "#fff7fc"
        out.append(f'<circle class="s" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{fill}" '
                   f'style="animation-delay:{rnd.uniform(0, 6):.1f}s"/>')
    return "".join(out)


def bezier(p0, p1, p2, p3):
    def f(t):
        u = 1 - t
        return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])
    return f


def trail(f, n, size, color, opacity=1.0, t0=0.0, t1=1.0, ease=1.0, stride=None, fade=None):
    """Alternating left/right paw prints along curve f(t); color may be a function of progress."""
    out = []
    for i in range(n):
        lin = i / (n - 1)
        t = t0 + (t1 - t0) * (1 - (1 - lin) ** ease)
        x, y = f(t)
        xa, ya = f(max(t - 1e-3, 0))
        xb, yb = f(min(t + 1e-3, 1))
        ang = math.atan2(yb - ya, xb - xa)
        s = size(lin) if callable(size) else size
        side = (stride(lin) if callable(stride) else (stride or s * .55)) * (1 if i % 2 else -1)
        px, py = x - math.sin(ang) * side, y + math.cos(ang) * side
        op = opacity * (fade(lin) if fade else 1)
        fill = f' fill="{color(lin)}"' if callable(color) else ""
        out.append(f'<use href="#paw" x="{px - s / 2:.1f}" y="{py - s / 2:.1f}" width="{s:.1f}" height="{s:.1f}" '
                   f'transform="rotate({math.degrees(ang) + 90:.1f} {px:.1f} {py:.1f})" opacity="{op:.2f}"{fill}/>')
    return f'<g fill="{PINK if callable(color) else color}">{"".join(out)}</g>'


def veil(gid, x, y, w, h, colors, blur, opacity, cls):
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    d = (f"M{x} {y + h * .55} C{x + w * .25} {y + h * .1} {x + w * .45} {y + h * .9} {x + w * .7} {y + h * .35} "
         f"S{x + w * .95} {y} {x + w} {y + h * .2} L{x + w} {y + h * .55} "
         f"C{x + w * .8} {y + h * .45} {x + w * .65} {y + h} {x + w * .45} {y + h * .75} "
         f"S{x + w * .15} {y + h * .6} {x} {y + h}Z")
    return (f'<linearGradient id="{gid}" x1="0" x2="1">{stops}</linearGradient>'
            f'<filter id="{gid}b" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="{blur}"/></filter>',
            f'<g filter="url(#{gid}b)" opacity="{opacity}"><path class="{cls}" d="{d}" fill="url(#{gid})"/></g>')


def contours(seed, cx, cy, rings, r0, step, amp, color, opacity, squash=.78, index_every=4):
    """Topographic contour lines: wobbly rings around a summit, every n-th ring a bit stronger."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 2 * math.pi) for _ in range(3)]
    out = []
    for k in range(rings):
        r = r0 + k * step
        a = amp * (1 + k * .18)
        pts = []
        for j in range(96):
            th = j / 96 * 2 * math.pi
            rr = r + a * (.6 * math.sin(3 * th + ph[0]) + .35 * math.sin(5 * th + ph[1]) + .5 * math.sin(2 * th + ph[2]))
            pts.append(f"{cx + rr * math.cos(th):.1f} {cy + rr * math.sin(th) * squash:.1f}")
        strong = k % index_every == index_every - 1
        out.append(f'<path d="M{" L".join(pts)}Z" fill="none" stroke="{color}" '
                   f'stroke-opacity="{opacity * (2.2 if strong else 1):.2f}" stroke-width="{1.4 if strong else 1}"/>')
    return "".join(out)


def tile_defs(tid):
    """Background of the dark tiles (hero, cards): night gradient + soft pink glow."""
    return (f'<linearGradient id="{tid}bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{NIGHT1}"/>'
            f'<stop offset="1" stop-color="{NIGHT0}"/></linearGradient>'
            f'<radialGradient id="{tid}glow" cx=".85" cy=".1" r=".7"><stop offset="0" stop-color="{PINK}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="{tid}title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{INK}"/>'
            f'<stop offset=".6" stop-color="{PINK_HI}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>')


# ── hero: a map sheet, the portrait revealed from under the clouds ─────
def hero(stats):
    W, H = 1200, 420
    CX, CY, R = 925, 205, 138
    import base64
    av = base64.b64encode((HERE / "avatar.jpg").read_bytes()).decode()
    rnd = random.Random(7)
    vd, v = veil("v1", 300, -10, 900, 170, [PEACH, PINK, LAVENDER], 34, .26, "veil")

    # clouds over the portrait: each puff rests outside (revealed) and drifts in to cover it
    puffs = [(0, 0, .62), (-.55, -.32, .5), (.55, -.3, .5), (-.5, .42, .5), (.52, .44, .5), (0, -.66, .44),
             (0, .7, .44), (-.82, .05, .4), (.84, .02, .4)]
    cloud_svg, cloud_css = [], []
    for i, (dx, dy, rr) in enumerate(puffs):
        ox, oy = (dx, dy) if (dx or dy) else (.35, -.9)
        n = math.hypot(ox, oy)
        ox, oy = ox / n * R * 1.55, oy / n * R * 1.55
        x, y = CX + dx * R + ox, CY + dy * R + oy
        fill = "#fff0f8" if i % 3 else "#fbd5ea"
        cloud_svg.append(f'<circle class="c{i}" cx="{x:.0f}" cy="{y:.0f}" r="{rr * R:.0f}" fill="{fill}"/>')
        cloud_css.append(f'.c{i}{{animation:c{i} 16s ease-in-out infinite}}'
                         f'@keyframes c{i}{{0%,10%,100%{{transform:translate({-ox:.0f}px,{-oy:.0f}px)}}'
                         f'36%,80%{{transform:translate(0,0)}}}}')
    ticks = []
    for d in range(0, 360, 5):
        long = d % 45 == 0
        r1, r2 = R + 18, R + (30 if long else 24)
        a = math.radians(d)
        ticks.append(f'<line x1="{CX + r1 * math.sin(a):.1f}" y1="{CY - r1 * math.cos(a):.1f}" '
                     f'x2="{CX + r2 * math.sin(a):.1f}" y2="{CY - r2 * math.cos(a):.1f}" '
                     f'stroke="{PINK_HI if long else MUTED}" stroke-opacity="{.85 if long else .35}" stroke-width="{2 if long else 1}"/>')
    letters = "".join(f'<text x="{CX + (R + 48) * math.sin(math.radians(d)):.0f}" '
                      f'y="{CY - (R + 48) * math.cos(math.radians(d)) + 6:.0f}" text-anchor="middle" class="sans" '
                      f'font-size="15" font-weight="700" fill="{PINK if l == "N" else MUTED}">{l}</text>'
                      for d, l in ((0, "N"), (90, "E"), (180, "S"), (270, "W")))

    defs = f'''{tile_defs("h")}{vd}
<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath>
<clipPath id="moon"><circle cx="{CX}" cy="{CY}" r="{R}"/></clipPath>
<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset=".6" stop-color="{PINK}" stop-opacity=".25"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
<linearGradient id="ringG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PINK_HI}"/><stop offset=".5" stop-color="{PINK}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="cloud" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>'''
    css = "".join(cloud_css) + f'''
.compass{{transform-origin:{CX}px {CY}px;animation:spin 90s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
@media (prefers-reduced-motion:reduce){{.compass,{",".join(f".c{i}" for i in range(len(puffs)))}{{animation:none}}}}'''

    chips, x = [], 76
    for word in ("Foundry VTT", "GIS", "Automation"):
        chip, w = pill(x, 236, word, PINK, size=11, fill_op=.12, text_fill=PINK_HI)
        chips.append(chip)
        x += w + 10
    # map scale bar, bottom left
    scale = []
    for i in range(4):
        scale.append(f'<rect x="{76 + i * 46}" y="352" width="46" height="7" fill="{PINK if i % 2 == 0 else "none"}" '
                     f'stroke="{PINK}" stroke-opacity=".8"/>')
    for i, label in enumerate(("0", "1", "2", "3", "4")):
        scale.append(f'<text x="{76 + i * 46}" y="378" text-anchor="middle" class="sans" font-size="10" fill="{MUTED}">{label}</text>')
    scale.append(f'<text x="276" y="361" class="sans" font-size="10" font-weight="600" letter-spacing="1.8" fill="{MUTED}">LEAGUES</text>')
    facts = (f'{stats["projects"]} projects  ·  {stats["downloads"]:,} downloads  ·  on GitHub since {stats["since"]}')

    body = f'''<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#hbg)"/>
<rect width="{W}" height="{H}" fill="url(#hglow)"/>
{contours(3, 260, 470, 14, 40, 26, 9, PINK, .07)}
{contours(5, 1130, -30, 9, 30, 24, 7, LAVENDER, .07)}
{stars(rnd, 46, 0, W, 0, H)}
{v}
<circle cx="{CX}" cy="{CY}" r="{R + 60}" fill="url(#halo)"/>
<g class="compass">{"".join(ticks)}</g>
{letters}
<circle cx="{CX}" cy="{CY}" r="{R}" fill="{NIGHT0}"/>
<g clip-path="url(#moon)">
<image x="{CX - R}" y="{CY - R}" width="{2 * R}" height="{2 * R}" href="data:image/jpeg;base64,{av}"/>
<g filter="url(#cloud)" opacity=".97">{"".join(cloud_svg)}</g>
</g>
<circle cx="{CX}" cy="{CY}" r="{R + 3}" fill="none" stroke="{PINK}" stroke-width="6" opacity=".5" filter="url(#glow)"/>
<circle cx="{CX}" cy="{CY}" r="{R + 3}" fill="none" stroke="url(#ringG)" stroke-width="4"/>
</g>
<text x="70" y="150" class="display" font-size="96" fill="url(#htitle)" letter-spacing="-4">Ragna</text>
<text x="76" y="204" class="serif" font-size="22" font-style="italic" fill="{MUTED}">paw-crafted Foundry modules, maps &amp; quiet tools.</text>
{"".join(chips)}
<text x="76" y="318" class="sans" font-size="12" font-weight="600" letter-spacing="1.6" fill="{MUTED}" opacity=".85">{escape(facts.upper())}</text>
{"".join(scale)}'''
    write("hero.svg", svg(W, H, body, defs, css, "Ragna – paw-crafted Foundry modules, maps and quiet tools"))


# ── section headers: numbered like map sheets ────────────────────────
def section(num, title, sub, name, seed):
    W, H = 1200, 92
    rnd = random.Random(seed)
    chip, w = pill(2, 30, num, PINK_DEEP, size=12, fill_op=.12, text_fill=ACCENT, pad=11, spacing=1)
    pts = []
    for i in range(61):
        x = i * 20
        pts.append(f"{x} {82 + 3 * math.sin(i * .5 + rnd.uniform(0, .4)):.1f}")
    body = f'''{chip}
<text x="{w + 16:.0f}" y="57" fill="{ACCENT}"><tspan class="display" font-size="36" letter-spacing="-1">{escape(title)}</tspan><tspan class="serif" font-size="20" font-style="italic" fill-opacity=".75" dx="14">— {escape(sub)}</tspan></text>
<path d="M{" L".join(pts)}" fill="none" stroke="{ACCENT}" stroke-opacity=".5" stroke-width="1.4" stroke-dasharray="2 7" stroke-linecap="round"/>'''
    write(name, svg(W, H, body, "", "", f"{num} – {title}: {sub}"))


# ── project cards: one image per project, each links to its repo ──────
def stat_row(x, y, info, size=13):
    parts, out = [], []
    if info.get("tag"):
        parts.append(info["tag"])
    if info.get("downloads"):
        parts.append(f'{info["downloads"]:,} downloads')
    if info.get("stars"):
        parts.append(f'★ {info["stars"]}')
    for i, p in enumerate(parts):
        chip, w = pill(x, y, p, PINK, size=size, fill_op=.1, text_fill=PINK_HI, pad=12, spacing=.4, upper=False)
        out.append(chip)
        x += w + 8
    return "".join(out)


def card(p, info, name, W=600, H=260, featured=False, side=None):
    """side="left"/"right": transparent gutter on the inner edge, so two cards placed
    side by side (no space between the images) align with the full-width featured card."""
    gutter = 8 if side else 0
    tid = "k"
    color = PLATFORM_COLORS.get(p["platform"], LAVENDER)
    seed = sum(map(ord, p["repo"]))
    title_size = 44 if featured else 32
    wrap_at, blurb_size, line_h = (40, 20, 28) if featured else (46, 17, 25)
    lines = wrap(p["blurb"], wrap_at)[:5 if featured else 3]
    top = 132 if featured else 112
    blurb = "".join(f'<text x="36" y="{top + 18 + i * line_h}" class="sans" font-size="{blurb_size}" fill="{MUTED}">{escape(l)}</text>'
                    for i, l in enumerate(lines))
    chips, x = [], 36
    if featured:
        chip, w = pill(x, 30, "Featured", PINK, size=11, fill_op=.16, text_fill=PINK_HI)
        chips.append(chip)
        x += w + 8
    chip, w = pill(x, 30, p["platform"], color, size=11, fill_op=.14)
    chips.append(chip)
    tags = ""
    if featured and p.get("tags"):
        tx = 36
        for t in p["tags"]:
            c, w = pill(tx, H - 132, f"#{t}", LAVENDER, size=12, fill_op=.08, text_fill=LAVENDER, pad=10, spacing=.3, upper=False)
            tags += c
            tx += w + 8
    if featured:
        # right half of one long card: the GIF (assets/atlas-demo-*.gif) is the left half
        r = 22
        shape = f"M0 0 H{W - r} A{r} {r} 0 0 1 {W} {r} V{H - r} A{r} {r} 0 0 1 {W - r} {H} H0 Z"
        edge = f"M0 .5 H{W - r} A{r - .5} {r - .5} 0 0 1 {W - .5} {r} V{H - r} A{r - .5} {r - .5} 0 0 1 {W - r} {H - .5} H0"
        seam = (f'<linearGradient id="kseam" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".45"/>'
                f'<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>')
        clip, frame = f'<path d="{shape}"/>', f'<path d="{edge}" fill="none" stroke="{PINK}" stroke-opacity=".45"/>'
        shadow = (f'<rect width="26" height="{H}" fill="url(#kseam)"/>'
                  f'<rect width="2" height="{H}" fill="{PINK}" opacity=".55"/>')
    else:
        seam, shadow = "", ""
        clip = f'<rect width="{W}" height="{H}" rx="22"/>'
        frame = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{PINK}" stroke-opacity=".3"/>'
    defs = tile_defs(tid) + seam + f'<clipPath id="kf">{clip}</clipPath>'
    body = f'''<g clip-path="url(#kf)">
<rect width="{W}" height="{H}" fill="url(#kbg)"/>
<rect width="{W}" height="{H}" fill="url(#kglow)"/>
{contours(seed, W - 40, 30, 8, 18, 20, 6, PINK, .1)}
<use href="#paw" x="{W - 150}" y="{H - 150}" width="190" height="190" fill="{PINK}" opacity=".05" transform="rotate(-18 {W - 55} {H - 55})"/>
{shadow}
</g>
{frame}
{"".join(chips)}
<text x="34" y="{top - 14 if featured else top - 12}" class="display" font-size="{title_size}" letter-spacing="-1.2" fill="url(#ktitle)">{escape(p["title"])}</text>
{blurb}
{tags}
{stat_row(36, H - 62, info)}
<text x="{W - 34}" y="{H - 40}" text-anchor="end" class="sans" font-size="15" font-weight="600" fill="{PINK_HI}">view on GitHub →</text>'''
    if side:
        dx = gutter if side == "right" else 0
        body = f'<g transform="translate({dx} 0)">{body}</g>'
    write(name, svg(W + gutter, H, body, defs, "", f'{p["title"]} – {p["platform"]}: {p["blurb"]}'))


# ── field notes: a few numbers from the walk ───────────────────────
def fieldnotes(notes):
    W, H = 1200, 168
    cols = len(notes)
    gap = 14
    colw = (W - gap * (cols - 1)) / cols
    items = []
    for i, (num, label, sub) in enumerate(notes):
        x = i * (colw + gap)
        sub = sub if len(sub) <= 26 else sub[:25] + "…"
        items.append(f'<rect x="{x + 1:.0f}" y="40" width="{colw - 2:.0f}" height="124" rx="18" fill="{PINK}" fill-opacity=".1" '
                     f'stroke="{PINK}" stroke-opacity=".55"/>'
                     f'<rect x="{x + 20:.0f}" y="40" width="34" height="3" rx="1.5" fill="{PINK_DEEP}"/>'
                     f'<text x="{x + 20:.0f}" y="96" class="display" font-size="38" letter-spacing="-1" fill="{ACCENT}">{escape(num)}</text>'
                     f'<text x="{x + 21:.0f}" y="122" class="sans" font-size="11" font-weight="600" letter-spacing="1.8" fill="{ACCENT}">{escape(label.upper())}</text>'
                     f'<text x="{x + 21:.0f}" y="146" class="serif" font-size="15" font-style="italic" fill="{ACCENT}" opacity=".75">{escape(sub)}</text>')
    chip, _ = pill(0, 4, "Field notes", PINK_DEEP, size=10.5, fill_op=.12, text_fill=ACCENT, pad=12)
    body = f'''{chip}{"".join(items)}'''
    write("fieldnotes.svg", svg(W, H, body, "", "", "Field notes: " + ", ".join(f"{n} {l}" for n, l, _ in notes)))


# ── footer: the trail ends at the wolf, under the aurora ──────────────
def footer():
    W, H = 1200, 340
    rnd = random.Random(21)
    v1d, v1 = veil("f1", -80, 10, 1360, 190, [PEACH, PINK, LAVENDER, VIOLET], 26, .5, "veil")
    v2d, v2 = veil("f2", 100, 40, 1000, 130, [PINK, LAVENDER], 30, .3, "veil2")
    defs = f'''{v1d}{v2d}<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT0}"/><stop offset=".7" stop-color="{NIGHT1}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient>
<linearGradient id="snow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8c2da"/><stop offset="1" stop-color="#a98fb5"/></linearGradient>
<linearGradient id="nameG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{INK}"/><stop offset=".6" stop-color="{PINK_HI}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'''
    f = bezier((-20, 330), (300, 300), (620, 312), (846, 262))
    tracks = trail(f, 20, lambda l: 20 - 7 * l, lambda l: mix("#8f6a9a", PINK_DEEP, l), .85, t0=.04, t1=.97, stride=lambda l: 9 - 3 * l)
    body = f'''<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars(rnd, 90, 0, W, 0, 230)}
{v2}{v1}
<path d="M0 270 C200 250 380 268 560 258 S900 236 1200 252 L1200 340 L0 340Z" fill="{HILL_FAR}" opacity=".8"/>
<path d="M0 304 C260 286 520 300 760 270 Q860 252 930 250 Q1040 252 1200 280 L1200 340 L0 340Z" fill="url(#snow)"/>
{tracks}
<use href="#wolf" x="838" y="142" width="116" height="116" fill="{NIGHT0}"/>
</g>
<text x="70" y="98" class="display" font-size="34" letter-spacing="-1" fill="url(#nameG)">Build things. Break things.</text>
<text x="72" y="138" class="serif" font-size="30" font-style="italic" fill="{PINK_HI}">Learn why they broke.</text>
<text x="74" y="178" class="sans" font-size="12" font-weight="600" letter-spacing="2.5" fill="{MUTED}">PAW-CRAFTED BY RAGNA  ·  THANKS FOR WALKING A BIT OF THE WAY</text>'''
    write("footer.svg", svg(W, H, body, defs, "", "Build things. Break things. Learn why they broke."))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE))
    from github_data import contributions, profile, release_stats, repos

    user = sys.argv[1] if len(sys.argv) > 1 else "ragnaykja"
    rs = repos(user)
    days = contributions(user)
    rel = release_stats(user, rs)
    total_dl = sum(d for _, d, _ in rel.values())
    stats = {
        "projects": len(rs),
        "contributions": sum(n for _, _, n in days),
        "downloads": total_dl,
        "since": profile(user)["created_at"][:4],
    }

    # field notes
    active = [d for d, lv, n in days if n]
    streak = best = 0
    prev = None
    for d in active:
        streak = streak + 1 if prev and (d - prev).days == 1 else 1
        best, prev = max(best, streak), d
    today = days[-1][0]
    if active:
        ago = (today - active[-1]).days
        last = "today" if ago == 0 else "yesterday" if ago == 1 else f"{ago} days ago"
    else:
        last = "not yet"
    top = max(rel.items(), key=lambda kv: kv[1][1]) if rel else None
    star_count = sum(r["stargazers_count"] for r in rs)
    notes = [
        (str(sum(c for c, _, _ in rel.values())), "releases shipped", f"across {sum(1 for c, _, _ in rel.values() if c)} projects"),
        (f"{top[1][1]:,}" if top else "0", "most downloaded", top[0] if top else "—"),
        (str(len(active)), "days on the trail", "in the last year"),
        (f"{best}", "longest streak", "day in a row" if best == 1 else "days in a row"),
        (last.split()[0] if last[0].isdigit() else last, "last tracks",
         " ".join(last.split()[1:]) + " · fresh snow" if last[0].isdigit() else "fresh snow"),
    ]
    if star_count:
        notes.insert(1, (str(star_count), "stars", "thank you"))

    # project cards
    projects = json.loads((HERE / "projects.json").read_text())
    by_name = {r["name"]: r for r in rs}

    def info(repo):
        count, dl, tag = rel.get(repo, (0, 0, None))
        return {"tag": tag, "downloads": dl, "stars": by_name.get(repo, {}).get("stargazers_count", 0)}

    print("building assets →", OUT, stats)
    for old in ("trailmap.svg", "chapter-1.svg", "chapter-2.svg", "chapter-3.svg"):
        (OUT / old).unlink(missing_ok=True)
    hero(stats)
    section("01", "featured", "the newest stop on the map", "section-featured.svg", 1)
    section("02", "the workshop", "things I've built", "section-workshop.svg", 2)
    section("03", "tracks", "a year on the trail", "section-tracks.svg", 3)
    feat = projects["featured"]
    card(feat, info(feat["repo"]), "card-featured.svg", W=600, H=402, featured=True)
    for i, p in enumerate(projects["workshop"]):
        card(p, info(p["repo"]), f'card-{p["repo"]}.svg', side="left" if i % 2 == 0 else "right")
    fieldnotes(notes)
    footer()
