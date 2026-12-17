#!/usr/bin/env python3
"""Build the profile README's SVG assets in the style of ehaan.is-a.dev:
warm paper, Syne + IBM Plex Mono, ASCII fields, pixel marks, terracotta dots.
Every asset comes in light and dark, desktop (896 wide) and mobile (420 wide).
Run: python3 build_assets.py  (then generate_contributions.py for the live activity panel)."""
import math, os, random
from ptype import Doc, THEMES, width

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
os.makedirs(A, exist_ok=True)
LAYOUTS = {"desktop": 896, "mobile": 420}


def write(name, doc):
    open(os.path.join(A, name), "w", encoding="utf-8").write(doc.svg())
    print("wrote", name)


# ---------- ASCII field (the portfolio's generative ring art, as characters) ----------
RAMP = " .:-=+*#%@"

# Soft per-ring tones from the portfolio palette: (light, dense) pairs for each theme.
RING_TONES = {
    "light": [("#E6C9B1", "#C99A74"), ("#C3D3EA", "#8EADD8"), ("#D3CFC4", "#9C998F")],
    "dark":  [("#4A3526", "#9A6A47"), ("#2B3A50", "#5B82B8"), ("#35332D", "#6F6C63")],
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


def pixels(doc, t, x, y, s=8, gap=5):
    for i, col in enumerate((t["ink"], t["accent"], t["blue"])):
        doc.add(f'<rect x="{x + i * (s + gap)}" y="{y}" width="{s}" height="{s}" fill="{col}"/>')


def cursor(doc, t, x, y, w, h):
    doc.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{t["accent"]}">'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')


def card(doc, t, W, H):
    doc.add(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="{t["paper"]}" stroke="{t["rule"]}"/>')
    doc.defs.append(f'<clipPath id="cardclip"><rect width="{W}" height="{H}" rx="16"/></clipPath>')


# ---------- Hero ----------
def hero(theme, layout):
    t, W = THEMES[theme], LAYOUTS[layout]
    m = layout == "mobile"
    H = 300 if m else 360
    d = Doc(W, H, "Ehaan Dadarkar, Full-Stack AI Engineer, Navi Mumbai, India")
    card(d, t, W, H)
    d.add('<g clip-path="url(#cardclip)">')
    if m:
        rings = [(330, 120, 70, 7), (380, 230, 52, 6), (250, 300, 95, 8)]
        ascii_field(d, t, 6, 18, W - 6, H - 18, rings, size=8, lh=10, fade=lambda x, y: smooth(250, 330, x) * band(y, H))
    else:
        rings = [(640, 150, 112, 9), (790, 255, 74, 7), (520, 330, 150, 10), (850, 70, 58, 6)]
        ascii_field(d, t, 10, 22, W - 10, H - 22, rings, size=10, lh=12, fade=lambda x, y: smooth(330, 600, x) * band(y, H))
    d.add("</g>")
    pad = 26 if m else 44
    d.text("mono", "NAVI MUMBAI, INDIA" if m else "NAVI MUMBAI, INDIA  ·  FULL-STACK AI ENGINEER",
           pad, 40 if m else 52, 9.5 if m else 11, t["muted"], track=1.9 if m else 2.4)
    pixels(d, t, W - pad - (30 if m else 34), 31 if m else 43, s=6 if m else 7, gap=6)
    size = 54 if m else 94
    y1 = 118 if m else 178
    y2 = y1 + size * 0.92
    d.text("syne400", "EHAAN", pad - 3, y1, size, t["ink"], track=-1)
    w2 = d.text("syne400", "DADARKAR", pad - 3, y2, size, t["ink"], track=-1)
    cursor(d, t, pad + w2 + size * 0.07, y2 - size * 0.62, size * 0.2, size * 0.62)
    yb = H - (34 if m else 44)
    d.add(f'<rect x="{pad}" y="{yb - 4}" width="{36 if m else 52}" height="1.5" fill="{t["blue"]}"/>')
    d.text("mono", "FULL-STACK AI ENGINEER" if m else "OPEN TO WORK", pad + (48 if m else 66), yb, 9.5 if m else 11,
           t["muted"], track=1.9 if m else 2.4)
    if not m:
        d.text("mono", "PRODUCTS · INTERFACES · SYSTEMS", W - pad, yb, 11, t["faint"], track=2.4, anchor="end")
    write(f"hero-{layout}-{theme}.svg", d)


# ---------- Link buttons ----------
def button(theme, key, label, filled):
    """Compact pills, sized so all three fit on one row even at phone width (~320px together)."""
    t = THEMES[theme]; size, track, padx = 11, 1.4, 14
    lw = width("mono", label, size, track); H = 36; W = int(round(padx + lw + 7 + 8 + padx))
    d = Doc(W, H, label.title())
    bg, fg, st = (t["ink"], t["paper"], t["ink"]) if filled else ("none", t["ink"], t["rule"] if theme == "light" else "#3A3832")
    d.add(f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="{H/2-0.75}" fill="{bg}" stroke="{st}" stroke-width="1.5"/>')
    d.text("mono", label, padx, 22, size, fg, track=track)
    d.text("mono", "↗", padx + lw + 7, 22.5, 12, t["accent"] if not filled else fg)
    write(f"btn-{key}-{theme}.svg", d)


# ---------- Marquee ----------
ITEMS = ["AI AGENTS", "RAG SYSTEMS", "WORKFLOW AUTOMATION", "COMPUTER VISION", "FULL-STACK APPS"]

def marquee(theme, layout):
    t, W = THEMES[theme], LAYOUTS[layout]; H = 46; size, track, gapw = 11.5, 2.6, 46
    d = Doc(W, H, "AI agents, RAG systems, workflow automation, computer vision, full-stack apps")
    d.defs.append('<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset="0.08" stop-color="#fff"/><stop offset="0.92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                  f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>')
    d.add(f'<rect y="0" width="{W}" height="1" fill="{t["rule"]}"/><rect y="{H-1}" width="{W}" height="1" fill="{t["rule"]}"/>')
    d.add('<g mask="url(#m)"><g>')
    x, seqw = 0.0, None
    for rep in range(4):
        for it in ITEMS:
            w = d.text("mono", it, x, 28, size, t["muted"], track=track)
            x += w + gapw / 2
            d.add(f'<circle cx="{x:.1f}" cy="24" r="2.6" fill="{t["accent"]}"/>')
            x += gapw / 2
        if rep == 0: seqw = x
    d.add(f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-seqw:.1f} 0" dur="{seqw/30:.0f}s" repeatCount="indefinite"/></g></g>')
    write(f"marquee-{layout}-{theme}.svg", d)


# ---------- Section headings ----------
def heading(theme, layout, key, plain, accent, meta, label):
    t, W = THEMES[theme], LAYOUTS[layout]; m = layout == "mobile"
    H = 78 if m else 96; size = 32 if m else 42
    d = Doc(W, H, label)
    w = d.text("syne400", plain, 0, H - 24, size, t["ink"], track=-0.5)
    d.text("syne400", accent, w + size * 0.22, H - 24, size, t["blue"], track=-0.5, skew=-12)
    d.text("mono", meta, W, H - 26, 9.5 if m else 11, t["faint"], track=2.4, anchor="end")
    d.add(f'<rect y="{H-1}" width="{W}" height="1" fill="{t["rule"]}"/>')
    write(f"head-{key}-{layout}-{theme}.svg", d)


# ---------- Selected work rows ----------
PROJECTS = [
    ("01", "MentorAI", "AI learning platform for active recall and adaptive learning", "AI LEARNING PLATFORM", "REACT · TYPESCRIPT · NODE.JS"),
    ("02", "Text2Dataset", "AI document intelligence and dataset extraction", "DOCUMENT INTELLIGENCE", "FASTAPI · PYTHON · MONGODB"),
    ("03", "ResQNet", "Multi-agent disaster response system, live demo", "MULTI-AGENT SYSTEM", "DEMO"),
    ("04", "VeriFace", "Browser-based facial attendance system", "COMPUTER VISION", "REACT · FACE-API.JS · TENSORFLOW.JS"),
]

def work(theme, layout):
    t, W = THEMES[theme], LAYOUTS[layout]; m = layout == "mobile"
    H = 92 if m else 112
    for num, name, desc, cat, stack in PROJECTS:
        d = Doc(W, H, f"{name}: {desc}")
        d.text("mono", num, 4, H / 2 + 4, 10.5 if m else 12, t["faint"], track=2)
        tx = 46 if m else 120
        d.text("syne400", name, tx, H / 2 + (4 if m else 6), 28 if m else 44, t["ink"], track=-0.8)
        d.text("mono", desc if not m else desc.split(",")[0], tx, H / 2 + (26 if m else 32), 9.6 if m else 12.5, t["muted"])
        cx = W - (20 if m else 22)
        d.add(f'<circle cx="{cx}" cy="{H/2}" r="{15 if m else 18}" fill="none" stroke="{t["rule"]}" stroke-width="1.3"/>')
        d.text("mono", "↗", cx, H / 2 + 4.5, 13, t["ink"], anchor="middle")
        if not m:
            rx = cx - 44
            d.text("mono", cat, rx, H / 2 - 4, 10.5, t["faint"], track=2.2, anchor="end")
            d.text("mono", stack, rx, H / 2 + 14, 10.5, t["muted"], track=1.6, anchor="end")
        d.add(f'<rect y="{H-1}" width="{W}" height="1" fill="{t["rule"]}"/>')
        write(f"work-{num}-{layout}-{theme}.svg", d)


# ---------- Stack ----------
STACK = ["TypeScript", "JavaScript", "React", "Next.js", "Node.js", "Express", "Python", "FastAPI",
         "LangGraph", "Supabase", "PostgreSQL", "MongoDB", "Docker", "Git", "Vercel"]

def stack(theme, layout):
    t, W = THEMES[theme], LAYOUTS[layout]; m = layout == "mobile"
    cols = 2 if m else 5; rows = math.ceil(len(STACK) / cols); rh = 46
    H = rows * rh + 1
    d = Doc(W, H, "Stack: " + ", ".join(STACK))
    cw = W / cols
    for i, nm in enumerate(STACK):
        c, r = i % cols, i // cols
        x, y = c * cw, r * rh
        d.add(f'<rect x="{x+2:.1f}" y="{y+rh/2-3:.1f}" width="6" height="6" fill="{t["accent"]}"/>')
        d.text("mono", f"{i+1:02d}", x + 18, y + rh / 2 + 4, 10, t["faint"], track=1.5)
        d.text("monom", nm, x + 46, y + rh / 2 + 4.5, 13, t["ink"])
    for r in range(rows + 1):
        d.add(f'<rect y="{r*rh}" width="{W}" height="1" fill="{t["rule"]}"/>')
    write(f"stack-{layout}-{theme}.svg", d)


# ---------- Open source panel (combined with live activity by generate_contributions.py) ----------
def opensource(theme):
    t = THEMES[theme]; W, H = 440, 252
    d = Doc(W, H, "Open source: 5 merged pull requests into SurfSense")
    d.add(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{t["rule"]}"/>')
    d.add(f'<rect x="28" y="32" width="7" height="7" fill="{t["accent"]}"/>')
    d.text("mono", "OPEN SOURCE", 44, 40, 11, t["muted"], track=2.4)
    d.text("mono", "UPSTREAM", W - 28, 40, 11, t["faint"], track=2.4, anchor="end")
    d.text("syne700", "5", 24, 126, 76, t["ink"])
    d.text("syne500", "merged PRs into SurfSense", 28, 158, 19, t["ink"], track=-0.2)
    d.text("mono", "Reviewed and shipped upstream", 28, 182, 12, t["muted"])
    d.add(f'<rect x="28" y="203" width="{W-56}" height="1" fill="{t["rule"]}"/>')
    d.text("mono", "MODSETTER/SURFSENSE ↗", 28, 229, 11, t["ink"], track=1.6)
    d.text("mono", "MERGED", W - 28, 229, 11, t["blue"], track=2.4, anchor="end")
    write(f"opensource-{theme}.svg", d)


# ---------- Footer ----------
def footer(theme, layout):
    t, W = THEMES[theme], LAYOUTS[layout]; m = layout == "mobile"
    H = 230 if m else 260
    d = Doc(W, H, "Have a good idea? Let's make it real. Open to remote internships and freelance AI work.")
    card(d, t, W, H)
    d.add('<g clip-path="url(#cardclip)">')
    if m:
        ascii_field(d, t, 6, 10, W - 6, H - 10, [(380, 60, 60, 6), (330, 200, 80, 7)], size=8, lh=10, fade=lambda x, y: smooth(230, 380, x))
    else:
        ascii_field(d, t, 10, 14, W - 10, H - 14, [(760, 90, 90, 8), (690, 250, 110, 9), (880, 220, 50, 6)], size=10, lh=12,
                    fade=lambda x, y: smooth(520, 720, x))
    d.add("</g>")
    pad = 26 if m else 44; size = 30 if m else 46
    d.text("mono", "CONTACT", pad, 44 if m else 54, 9.5 if m else 11, t["muted"], track=2.4)
    y1 = (98 if m else 118)
    d.text("syne500", "Have a good idea?", pad - 2, y1, size, t["ink"], track=-0.6)
    w = d.text("syne500", "Let’s make it ", pad - 2, y1 + size * 1.12, size, t["ink"], track=-0.6)
    w2 = d.text("syne500", "real", pad - 2 + w, y1 + size * 1.12, size, t["blue"], track=-0.6, skew=-12)
    d.text("syne500", ".", pad - 2 + w + w2 + 2, y1 + size * 1.12, size, t["ink"])
    yb = H - (30 if m else 40)
    d.add(f'<rect x="{pad}" y="{yb-4}" width="{30 if m else 52}" height="1.5" fill="{t["blue"]}"/>')
    d.text("mono", "OPEN TO INTERNSHIPS + FREELANCE AI" if m else "OPEN TO REMOTE INTERNSHIPS AND FREELANCE AI WORK",
           pad + (40 if m else 66), yb, 9 if m else 11, t["muted"], track=1.6 if m else 2.4)
    write(f"footer-{layout}-{theme}.svg", d)


if __name__ == "__main__":
    for theme in THEMES:
        for layout in LAYOUTS:
            hero(theme, layout); marquee(theme, layout); work(theme, layout); stack(theme, layout); footer(theme, layout)
            heading(theme, layout, "work", "Selected", "work", "04 PROJECTS", "Selected work")
            heading(theme, layout, "stack", "Tech", "stack", "15 TOOLS", "Tech stack")
        button(theme, "portfolio", "PORTFOLIO", True)
        button(theme, "linkedin", "LINKEDIN", False)
        button(theme, "email", "EMAIL", False)
        opensource(theme)
    print("done")
