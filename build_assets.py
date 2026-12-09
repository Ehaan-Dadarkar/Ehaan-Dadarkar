#!/usr/bin/env python3
"""Build variant E SVG assets from Ehaan's Stitch design tokens. Self-hosted, no third-party runtime."""
import base64, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
os.makedirs(A, exist_ok=True)
F = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
BG, SURFACE, ELEV, BORDER = "#0B0714", "#120A24", "#1D1136", "#2E1A52"
WHITE, MUTED, VIOLET, BRIGHT, MAGENTA, LIME = "#F5F3FF", "#A79FC4", "#7C3AED", "#A855F7", "#D946EF", "#A3E635"

def write(name, svg):
    open(os.path.join(A, name), "w").write(svg + "\n"); print("wrote", name)

gengar = base64.b64encode(open(os.path.join(A, "gengar.gif"), "rb").read()).decode()

def hero(name, W, H, name_size, gengar_w, mobile=False):
    pad = 24 if mobile else 36
    gy = 70 if mobile else 56
    gx = W - gengar_w - (6 if mobile else 30)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ehaan Dadarkar, Full-Stack AI Engineer">
<defs>
<linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BRIGHT}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>
<radialGradient id="aura"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.55"/><stop offset="0.6" stop-color="{VIOLET}" stop-opacity="0.18"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="{BG}"/>
<text x="{pad}" y="34" font-family="{F}" font-size="{9.5 if mobile else 12}" font-weight="700" letter-spacing="2.5" fill="{MUTED}">NAVI MUMBAI, INDIA — FULL-STACK AI ENGINEER</text>
<rect x="{W-pad-34}" y="26" width="8" height="8" fill="{VIOLET}" opacity="{0 if mobile else 1}"/><rect x="{W-pad-21}" y="26" width="8" height="8" fill="{MAGENTA}" opacity="{0 if mobile else 1}"/><rect x="{W-pad-8}" y="26" width="8" height="8" fill="{LIME}" opacity="{0 if mobile else 1}"/>
<circle cx="{gx+gengar_w/2}" cy="{gy+gengar_w/2}" r="{gengar_w*0.72}" fill="url(#aura)"/>
<text x="{pad-4}" y="{gy+name_size*0.82}" font-family="{F}" font-size="{name_size}" font-weight="800" letter-spacing="-3" fill="{WHITE}">EHAAN</text>
<text x="{pad-4}" y="{gy+name_size*1.72}" font-family="{F}" font-size="{name_size}" font-weight="800" letter-spacing="-3" fill="url(#name)">DADARKAR</text>
<image xlink:href="data:image/gif;base64,{gengar}" x="{gx}" y="{gy}" width="{gengar_w}" height="{gengar_w}" style="image-rendering:pixelated"/>
</svg>'''
    write(name, svg)

hero("hero-desktop.svg", 896, 330, 118, 190)
hero("hero-mobile.svg", 420, 238, 62, 104, mobile=True)

# Marquee
seq = "AI AGENTS ◆ RAG SYSTEMS ◆ WORKFLOW AUTOMATION ◆ COMPUTER VISION ◆ FULL-STACK APPS ◆ "
write("marquee.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="896" height="40" viewBox="0 0 896 40" role="img" aria-label="AI agents, RAG systems, workflow automation, computer vision, full-stack apps">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5A00C6"/><stop offset="0.5" stop-color="{VIOLET}"/><stop offset="1" stop-color="#5A00C6"/></linearGradient></defs>
<rect width="896" height="40" fill="url(#g)"/><rect width="896" height="1" fill="{MAGENTA}"/><rect y="39" width="896" height="1" fill="{MAGENTA}"/>
<g font-family="{F}" font-size="14" font-weight="700" letter-spacing="2" fill="{WHITE}">
<text x="0" y="26">{seq}{seq}<animateTransform attributeName="transform" type="translate" from="0 0" to="-760 0" dur="22s" repeatCount="indefinite"/></text>
</g></svg>''')

write("marquee-mobile.svg", open(os.path.join(A,"marquee.svg")).read().replace('width="896" height="40" viewBox="0 0 896 40"','width="420" height="40" viewBox="0 0 420 40"').replace('width="896" height="40"','width="420" height="40"').replace('width="896" height="1"','width="420" height="1"'))

# Open source plate (lime, per Stitch)
write("opensource.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="252" viewBox="0 0 440 252" role="img" aria-label="Open source: 5 merged pull requests into SurfSense">
<rect width="440" height="252" rx="10" fill="{LIME}"/>
<text x="28" y="44" font-family="{F}" font-size="13" font-weight="800" letter-spacing="3" fill="{BG}">OPEN SOURCE</text>
<text x="398" y="46" font-family="{F}" font-size="14" fill="{BG}">◆</text>
<text x="26" y="128" font-family="{F}" font-size="76" font-weight="800" fill="{BG}">5</text>
<text x="28" y="162" font-family="{F}" font-size="21" font-weight="800" fill="{BG}">merged PRs into SurfSense</text>
<text x="28" y="188" font-family="{F}" font-size="15" fill="{BG}">Reviewed and shipped upstream</text>
<line x1="28" y1="212" x2="412" y2="212" stroke="{BG}" stroke-opacity="0.35"/>
<text x="28" y="236" font-family="{F}" font-size="14" font-weight="700" fill="{BG}" text-decoration="underline">MODSetter/SurfSense ↗</text>
<text x="412" y="236" text-anchor="end" font-family="{F}" font-size="14" fill="{BG}">Upstream Merged</text>
</svg>''')

# Work rows
projects = [
    ("01", "MentorAI", "AI-powered learning assistant (RAG).", VIOLET),
    ("02", "Text2Dataset", "Intelligent document processing and data extraction.", MAGENTA),
    ("03", "ResQNet", "Multi-agent disaster response system — demo.", LIME),
    ("04", "VeriFace", "Browser-based face-recognition attendance.", BRIGHT),
]
def work(suffix, W, title, desc, mobile=False):
    rh = 110
    for num, pname, pdesc, accent in projects:
        row = f'''<line x1="0" y1="0" x2="{W}" y2="0" stroke="{BORDER}"/>
<rect x="2" y="{rh*0.28}" width="4" height="{rh*0.44}" rx="2" fill="{accent}"/>
<text x="24" y="{rh*0.62}" font-family="{F}" font-size="{30 if mobile else 36}" font-weight="700" fill="{accent}">{num}</text>
<text x="{86 if mobile else 110}" y="{rh*0.48}" font-family="{F}" font-size="{title}" font-weight="700" fill="{WHITE}">{pname}</text>
<text x="{86 if mobile else 110}" y="{rh*0.74}" font-family="{F}" font-size="{desc}" fill="{MUTED}">{pdesc.replace("Intelligent document","Document") if mobile else pdesc}</text>
<circle cx="{W-34}" cy="{rh/2}" r="19" fill="none" stroke="{accent}"/><text x="{W-34}" y="{rh/2+5}" text-anchor="middle" font-family="{F}" font-size="13.5" fill="{WHITE}">↗</text>'''
        write(f"work-{num}-{suffix}-v2.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{rh}" viewBox="0 0 {W} {rh}" role="img" aria-label="{pname}">
<style>.row{{transition:fill .15s ease-out}}.row:hover{{fill:#1D1136}}</style><rect class="row" width="{W}" height="{rh}" fill="{BG}"/>{row}
<line x1="0" y1="{rh-1}" x2="{W}" y2="{rh-1}" stroke="{BORDER}"/></svg>''')
work("desktop", 896, 40, 17)
work("mobile", 420, 30, 13.5, mobile=True)

# Stack chips with logos extracted from the Stitch file (logos.json)
logos = json.load(open(os.path.join(HERE, "logos.json")))
names = ["TypeScript","JavaScript","React","Next.js","Node.js","Express","Python","FastAPI","LangGraph","Supabase","PostgreSQL","MongoDB","Docker","Git","Vercel"]
def stack(name, W, cols, chip_h=44, gap=10):
    rows = (len(names) + cols - 1) // cols
    H = rows * chip_h + (rows - 1) * gap
    cw = (W - (cols - 1) * gap) / cols
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Stack">',
             f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    for i, (nm, logo) in enumerate(zip(names, logos)):
        x = (i % cols) * (cw + gap); y = (i // cols) * (chip_h + gap)
        inner = logo[logo.index(">") + 1:logo.rindex("</svg>")]
        parts.append(f'<rect x="{x:.0f}" y="{y}" width="{cw:.0f}" height="{chip_h}" rx="8" fill="{SURFACE}" stroke="{BORDER}"/>')
        parts.append(f'<svg x="{x+14:.0f}" y="{y+chip_h/2-10:.0f}" width="20" height="20" viewBox="0 0 24 24">{inner}</svg>')
        parts.append(f'<text x="{x+44:.0f}" y="{y+chip_h/2+5:.0f}" font-family="{F}" font-size="15" font-weight="600" fill="{WHITE}">{nm}</text>')
    parts.append("</svg>")
    write(name, "\n".join(parts))
stack("stack-desktop.svg", 896, 5)
stack("stack-mobile.svg", 420, 2)
print("done")

# Link buttons (reference: mono sentence case, plum fill, violet border, magenta arrow)
def button(name, label, w):
    write(name, f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="34" viewBox="0 0 {w} 34" role="img" aria-label="{label}">
<style>.btn{{transition:fill .15s ease-out,stroke .15s ease-out}}.btn:hover{{fill:#2A174D;stroke:#D946EF}}</style><rect class="btn" width="{w}" height="34" rx="8" fill="#150B2E" stroke="{VIOLET}"/>
<text x="{w/2-8}" y="22" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="13.5" fill="{WHITE}">{label}</text>
<text x="{w/2+len(label)*4.2+7}" y="22" text-anchor="middle" font-family="{F}" font-size="13" fill="{MAGENTA}">↗</text></svg>''')
button("btn-portfolio-v3.svg", "Portfolio", 112)
button("btn-linkedin-v3.svg", "LinkedIn", 108)
button("btn-email-v3.svg", "Email", 82)
