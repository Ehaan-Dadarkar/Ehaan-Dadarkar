#!/usr/bin/env python3
"""Build the profile README's SVG assets in the style of ehaan.is-a.dev:
Syne + IBM Plex Mono, ASCII ring fields, pixel marks, terracotta and blue accents, on GitHub's own surfaces.
Every asset comes in light and dark. Each one holds its own phone layout (see RESPONSIVE_CSS in ptype.py),
so the README needs only GitHub's documented (prefers-color-scheme: dark) switch.
Run: python3 build_assets.py  (then generate_contributions.py for the live activity panel)."""
import math, os, random
from ptype import Doc, THEMES, width, RESPONSIVE_CSS

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
os.makedirs(A, exist_ok=True)
W0 = 896


def write(name, doc):
    doc.defs.append(RESPONSIVE_CSS)
    open(os.path.join(A, name), "w", encoding="utf-8").write(doc.svg())
    print("wrote", name)


# ---------- ASCII field (the portfolio's generative ring art, as characters) ----------
RAMP = " .:-=+*#%@"

# Soft per-ring tones from the portfolio palette: (light, dense) pairs for each theme.
RING_TONES = {
    "light": [("#E6C9B1", "#C99A74"), ("#C3D3EA", "#8EADD8"), ("#D1D9E0", "#9AA4AF")],
    "dark":  [("#4A3526", "#9A6A47"), ("#22324A", "#5B82B8"), ("#262C36", "#656C76")],
}


def ascii_field(doc, t, x0, y0, W, H, rings, size=10, lh=12, fade=None, seed=7, frames=16, dur=9.6, tones=None):
    """Draw the ring field as `frames` frames that crossfade in a loop. Each ring carries a pattern of
    dense and light arcs that turns counter-clockwise, and each ring has its own soft tone.
    Uses CSS keyframes inside the SVG (no JS), and holds still on frame 0 for prefers-reduced-motion."""
    pal = RING_TONES["dark" if t is THEMES["dark"] else "light"]
    tones = tones or list(range(len(rings)))
    cw = width("mono", "M", size)
    cols, rows = int(W / cw), int(H / lh)
    base = random.Random(seed)
    noise = [[(base.random() - 0.5) * 0.18 for _ in range(cols)] for _ in range(rows)]
    lobes = [3, 4, 3, 5, 4]
    for k in range(frames):
        flick = random.Random(seed * 101 + k)
        layers = {}  # (tone, dense) -> rows of chars
        for r in range(rows):
            for c in range(cols):
                px, py = x0 + c * cw, y0 + r * lh
                v, best = 0.0, 0
                for i, (cx, cy, rad, wid) in enumerate(rings):
                    dx, dy = (px - cx) * 0.9, py - cy
                    d = math.hypot(dx, dy)
                    m = lobes[i % len(lobes)]
                    # y points down, so a growing offset turns the pattern counter-clockwise on screen.
                    phi = 2 * math.pi * k / frames / m
                    arc = 0.62 + 0.38 * math.cos(m * (math.atan2(dy, dx) + phi) + i * 1.3)
                    vi = math.exp(-((d - rad) / wid) ** 2) * arc
                    if vi > v: v, best = vi, i
                v += noise[r][c] + (flick.random() - 0.5) * 0.08
                if fade: v *= fade(px, py)
                n = max(0, min(len(RAMP) - 1, int(v * len(RAMP))))
                if v <= 0.12: continue
                key = (tones[best] % len(pal), n >= 7)
                layers.setdefault(key, [[" "] * cols for _ in range(rows)])[r][c] = RAMP[n]
        doc.add(f'<g class="af af{k}">')
        for (tone, dense), grid in sorted(layers.items()):
            col = pal[tone][1 if dense else 0]
            for r in range(rows):
                line = "".join(grid[r]).rstrip()
                if line.strip():
                    doc.text("mono", line, x0, y0 + r * lh, size, col, opacity="0.75" if dense else None)
        doc.add("</g>")
    step = 100 / frames; xf = step * 0.7
    delays = "".join(f".af{k}{{animation-delay:{-((frames - k) % frames) * dur / frames:.3f}s}}" for k in range(frames))
    doc.defs.append(
        "<style>"
        f".af{{opacity:0;animation:afx {dur}s linear infinite}}"
        f"@keyframes afx{{0%{{opacity:0}}{xf:.2f}%{{opacity:1}}{step:.2f}%{{opacity:1}}{step + xf:.2f}%{{opacity:0}}100%{{opacity:0}}}}"
        f"{delays}"
        "@media (prefers-reduced-motion:reduce){.af{animation:none}.af0{opacity:1}}"
        "</style>")


def smooth(a, b, x):
    k = max(0.0, min(1.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def band(y, H, top=72, bottom=70):
    """Keep the top label row and bottom label row clear of ASCII."""
    return smooth(top - 22, top, y) * (1 - smooth(H - bottom - 10, H - bottom + 10, y))


def pixels(doc, t, x, y, s=8, gap=5, cls=None):
    c = f' class="{cls}"' if cls else ""
    for i, col in enumerate((t["ink"], t["accent"], t["blue"])):
        doc.add(f'<rect{c} x="{x + i * (s + gap)}" y="{y}" width="{s}" height="{s}" fill="{col}"/>')


def rule(doc, t, x, y, w, h=1.5, fill=None, cls=None):
    c = f' class="{cls}"' if cls else ""
    doc.add(f'<rect{c} x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or t["rule"]}"/>')


def cursor(doc, t, x, y, w, h):
    doc.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{t["accent"]}">'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')


def card(doc, t, W, H):
    doc.add(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="{t["paper"]}" stroke="{t["rule"]}"/>')
    doc.defs.append(f'<clipPath id="cardclip"><rect width="{W}" height="{H}" rx="16"/></clipPath>')


# Phone text sizes, in image units. The 896-wide images show at about 0.4x on a phone,
# so 22-24 units reads as roughly 9-10px there.
LBL_D, LBL_M = 11, 24


# ---------- Hero ----------
def hero(theme):
    t, W, H = THEMES[theme], W0, 360
    d = Doc(W, H, "Ehaan Dadarkar, Full-Stack AI Engineer, Navi Mumbai, India")
    card(d, t, W, H)
    d.add('<g clip-path="url(#cardclip)">')
    rings = [(640, 150, 112, 9), (790, 255, 74, 7), (520, 330, 150, 10), (850, 70, 58, 6)]
    ascii_field(d, t, 10, 22, W - 10, H - 22, rings, size=10, lh=12, fade=lambda x, y: smooth(330, 600, x) * band(y, H))
    d.add("</g>")
    pad = 44
    d.text("mono", "NAVI MUMBAI, INDIA  ·  FULL-STACK AI ENGINEER", pad, 52, LBL_D, t["muted"], track=2.4, cls="d")
    d.text("mono", "NAVI MUMBAI, INDIA", pad, 64, LBL_M, t["muted"], track=2.6, cls="m")
    pixels(d, t, W - pad - 34, 43, s=7, gap=6, cls="d")
    pixels(d, t, W - pad - 66, 44, s=14, gap=12, cls="m")
    size, y1 = 94, 178
    y2 = y1 + size * 0.92
    d.text("syne400", "EHAAN", pad - 3, y1, size, t["ink"], track=-1)
    w2 = d.text("syne400", "DADARKAR", pad - 3, y2, size, t["ink"], track=-1)
    cursor(d, t, pad + w2 + size * 0.07, y2 - size * 0.62, size * 0.2, size * 0.62)
    yb = H - 44
    rule(d, t, pad, yb - 4, 52, fill=t["blue"], cls="d")
    d.text("mono", "OPEN TO WORK", pad + 66, yb, LBL_D, t["muted"], track=2.4, cls="d")
    d.text("mono", "PRODUCTS · INTERFACES · SYSTEMS", W - pad, yb, LBL_D, t["faint"], track=2.4, anchor="end", cls="d")
    rule(d, t, pad, yb - 9, 70, h=3, fill=t["blue"], cls="m")
    d.text("mono", "OPEN TO WORK", pad + 90, yb, LBL_M, t["muted"], track=2.6, cls="m")
    write(f"hero-{theme}.svg", d)


# ---------- Link buttons ----------
def button(theme, key, label, filled):
    """Compact pills, sized so all three fit on one row even at phone width (~320px together)."""
    t = THEMES[theme]; size, track, padx = 11, 1.4, 14
    lw = width("mono", label, size, track); H = 36; W = int(round(padx + lw + 7 + 8 + padx))
    d = Doc(W, H, label.title())
    bg, fg, st = (t["ink"], t["paper"], t["ink"]) if filled else (t["paper"], t["ink"], t["rule"])
    d.add(f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="{H/2-0.75}" fill="{bg}" stroke="{st}" stroke-width="1.5"/>')
    d.text("mono", label, padx, 22, size, fg, track=track)
    d.text("mono", "↗", padx + lw + 7, 22.5, 12, t["accent"] if not filled else fg)
    open(os.path.join(A, f"btn-{key}-{theme}.svg"), "w", encoding="utf-8").write(d.svg()); print("wrote", f"btn-{key}-{theme}.svg")


# ---------- Marquee ----------
ITEMS = ["AI AGENTS", "RAG SYSTEMS", "WORKFLOW AUTOMATION", "COMPUTER VISION", "FULL-STACK APPS"]

def marquee(theme):
    t, W, H = THEMES[theme], W0, 64
    d = Doc(W, H, "AI agents, RAG systems, workflow automation, computer vision, full-stack apps")
    d.defs.append('<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset="0.08" stop-color="#fff"/><stop offset="0.92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                  f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>')
    rule(d, t, 0, 0, W, 1); rule(d, t, 0, H - 1, W, 1)
    for cls, size, track, gapw, r, speed in (("d", 11.5, 2.6, 46, 2.6, 30), ("m", 26, 3, 80, 5.5, 60)):
        d.add(f'<g class="{cls}" mask="url(#m)"><g>')
        x, seqw = 0.0, None
        for rep in range(4):
            for it in ITEMS:
                w = d.text("mono", it, x, H / 2 + size * 0.36, size, t["muted"], track=track)
                x += w + gapw / 2
                d.add(f'<circle cx="{x:.1f}" cy="{H/2:.1f}" r="{r}" fill="{t["accent"]}"/>')
                x += gapw / 2
            if rep == 0: seqw = x
        d.add(f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-seqw:.1f} 0" dur="{seqw/speed:.0f}s" repeatCount="indefinite"/></g></g>')
    write(f"marquee-{theme}.svg", d)


# ---------- Section headings ----------
def heading(theme, key, plain, accent, meta, label):
    t, W, H = THEMES[theme], W0, 96
    size = 42
    d = Doc(W, H, label)
    w = d.text("syne400", plain, 0, H - 24, size, t["ink"], track=-0.5)
    d.text("syne400", accent, w + size * 0.22, H - 24, size, t["blue"], track=-0.5, skew=-12)
    d.text("mono", meta, W, H - 26, LBL_D, t["faint"], track=2.4, anchor="end", cls="d")
    d.text("mono", meta, W, H - 26, 22, t["faint"], track=2.4, anchor="end", cls="m")
    rule(d, t, 0, H - 1, W, 1)
    write(f"head-{key}-{theme}.svg", d)


# ---------- Selected work rows ----------
PROJECTS = [
    ("01", "MentorAI", "AI learning platform for active recall and adaptive learning", "AI LEARNING PLATFORM", "REACT · TYPESCRIPT · NODE.JS"),
    ("02", "Text2Dataset", "AI document intelligence and dataset extraction", "DOCUMENT INTELLIGENCE", "FASTAPI · PYTHON · MONGODB"),
    ("03", "ResQNet", "Multi-agent disaster response system, live demo", "MULTI-AGENT SYSTEM", "DEMO"),
    ("04", "VeriFace", "Browser-based facial attendance system", "COMPUTER VISION", "REACT · FACE-API.JS · TENSORFLOW.JS"),
]

def work(theme):
    t, W, H = THEMES[theme], W0, 112
    for num, name, desc, cat, stack in PROJECTS:
        d = Doc(W, H, f"{name}: {desc}")
        # wide layout
        d.text("mono", num, 4, H / 2 + 4, 12, t["faint"], track=2, cls="d")
        d.text("syne400", name, 120, H / 2 + 6, 44, t["ink"], track=-0.8, cls="d")
        d.text("mono", desc, 120, H / 2 + 32, 12.5, t["muted"], cls="d")
        cx = W - 22
        d.add(f'<circle class="d" cx="{cx}" cy="{H/2}" r="18" fill="none" stroke="{t["rule"]}" stroke-width="1.3"/>')
        d.text("mono", "↗", cx, H / 2 + 4.5, 13, t["ink"], anchor="middle", cls="d")
        d.text("mono", cat, cx - 44, H / 2 - 4, 10.5, t["faint"], track=2.2, anchor="end", cls="d")
        d.text("mono", stack, cx - 44, H / 2 + 14, 10.5, t["muted"], track=1.6, anchor="end", cls="d")
        # phone layout
        d.text("mono", num, 4, H / 2 - 2, 22, t["faint"], track=2, cls="m")
        d.text("syne400", name, 96, H / 2 + 6, 54, t["ink"], track=-1, cls="m")
        d.text("mono", cat, 98, H / 2 + 40, 21, t["muted"], track=1.6, cls="m")
        cx = W - 34
        d.add(f'<circle class="m" cx="{cx}" cy="{H/2}" r="30" fill="none" stroke="{t["rule"]}" stroke-width="2.4"/>')
        d.text("mono", "↗", cx, H / 2 + 10, 28, t["ink"], anchor="middle", cls="m")
        rule(d, t, 0, H - 1, W, 1)
        write(f"work-{num}-{theme}.svg", d)


# ---------- Stack ----------
STACK = ["TypeScript", "JavaScript", "React", "Next.js", "Node.js", "Express", "Python", "FastAPI",
         "LangGraph", "Supabase", "PostgreSQL", "MongoDB", "Docker", "Git", "Vercel"]

def stack(theme):
    t, W = THEMES[theme], W0
    cols = 5; rows = math.ceil(len(STACK) / cols); rh = 46
    H = rows * rh + 1
    d = Doc(W, H, "Stack: " + ", ".join(STACK))
    cw = W / cols
    for i, nm in enumerate(STACK):
        c, r = i % cols, i // cols
        x, y = c * cw, r * rh
        d.add(f'<rect class="d" x="{x+2:.1f}" y="{y+rh/2-3:.1f}" width="6" height="6" fill="{t["accent"]}"/>')
        d.text("mono", f"{i+1:02d}", x + 18, y + rh / 2 + 4, 10, t["faint"], track=1.5, cls="d")
        d.text("monom", nm, x + 46, y + rh / 2 + 4.5, 13, t["ink"], cls="d")
        d.add(f'<rect class="m" x="{x+2:.1f}" y="{y+rh/2-5:.1f}" width="10" height="10" fill="{t["accent"]}"/>')
        d.text("monom", nm, x + 20, y + rh / 2 + 8.5, 23, t["ink"], cls="m")
    for r in range(rows + 1):
        rule(d, t, 0, r * rh, W, 1)
    write(f"stack-{theme}.svg", d)


# ---------- Open source panel (combined with live activity by generate_contributions.py) ----------
def opensource(theme):
    t = THEMES[theme]; W, H = 440, 252
    d = Doc(W, H, "Open source: 5 merged pull requests into SurfSense")
    d.add(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{t["paper"]}" stroke="{t["rule"]}"/>')
    d.add(f'<rect x="28" y="32" width="7" height="7" fill="{t["accent"]}" class="d"/>')
    d.add(f'<rect x="28" y="28" width="14" height="14" fill="{t["accent"]}" class="m"/>')
    d.text("mono", "OPEN SOURCE", 44, 40, 11, t["muted"], track=2.4, cls="d")
    d.text("mono", "UPSTREAM", W - 28, 40, 11, t["faint"], track=2.4, anchor="end", cls="d")
    d.text("mono", "OPEN SOURCE", 54, 43, 22, t["muted"], track=2.2, cls="m")
    d.text("syne700", "5", 24, 126, 76, t["ink"])
    d.text("syne500", "merged PRs into SurfSense", 28, 158, 19, t["ink"], track=-0.2, cls="d")
    d.text("mono", "Reviewed and shipped upstream", 28, 182, 12, t["muted"], cls="d")
    d.text("syne500", "merged PRs", 100, 116, 34, t["ink"], track=-0.4, cls="m")
    d.text("mono", "into SurfSense", 28, 174, 24, t["muted"], cls="m")
    rule(d, t, 28, 203, W - 56, 1)
    d.text("mono", "MODSETTER/SURFSENSE ↗", 28, 229, 11, t["ink"], track=1.6, cls="d")
    d.text("mono", "MERGED", W - 28, 229, 11, t["blue"], track=2.4, anchor="end", cls="d")
    d.text("mono", "SURFSENSE ↗", 28, 236, 22, t["ink"], track=1.6, cls="m")
    d.text("mono", "MERGED", W - 28, 236, 22, t["blue"], track=2, anchor="end", cls="m")
    write(f"opensource-{theme}.svg", d)


# ---------- Footer ----------
def footer(theme):
    t, W, H = THEMES[theme], W0, 260
    d = Doc(W, H, "Have a good idea? Let's make it real. Open to remote internships and freelance AI work.")
    card(d, t, W, H)
    d.add('<g clip-path="url(#cardclip)">')
    ascii_field(d, t, 10, 14, W - 10, H - 14, [(760, 90, 90, 8), (690, 250, 110, 9), (880, 220, 50, 6)], size=10, lh=12,
                fade=lambda x, y: smooth(520, 720, x))
    d.add("</g>")
    pad, size = 44, 46
    d.text("mono", "CONTACT", pad, 54, LBL_D, t["muted"], track=2.4, cls="d")
    d.text("mono", "CONTACT", pad, 62, LBL_M, t["muted"], track=2.6, cls="m")
    y1 = 124
    d.text("syne500", "Have a good idea?", pad - 2, y1, size, t["ink"], track=-0.6)
    w = d.text("syne500", "Let’s make it ", pad - 2, y1 + size * 1.12, size, t["ink"], track=-0.6)
    w2 = d.text("syne500", "real", pad - 2 + w, y1 + size * 1.12, size, t["blue"], track=-0.6, skew=-12)
    d.text("syne500", ".", pad - 2 + w + w2 + 2, y1 + size * 1.12, size, t["ink"])
    yb = H - 40
    rule(d, t, pad, yb - 4, 52, fill=t["blue"], cls="d")
    d.text("mono", "OPEN TO REMOTE INTERNSHIPS AND FREELANCE AI WORK", pad + 66, yb, LBL_D, t["muted"], track=2.4, cls="d")
    rule(d, t, pad, yb - 8, 40, h=3, fill=t["blue"], cls="m")
    d.text("mono", "OPEN TO INTERNSHIPS + FREELANCE AI", pad + 56, yb, 20, t["muted"], track=1.2, cls="m")
    write(f"footer-{theme}.svg", d)


if __name__ == "__main__":
    for theme in THEMES:
        hero(theme); marquee(theme); work(theme); stack(theme); footer(theme)
        heading(theme, "work", "Selected", "work", "04 PROJECTS", "Selected work")
        heading(theme, "stack", "Tech", "stack", "15 TOOLS", "Tech stack")
        button(theme, "portfolio", "PORTFOLIO", True)
        button(theme, "linkedin", "LINKEDIN", False)
        button(theme, "email", "EMAIL", False)
        opensource(theme)
    print("done")
