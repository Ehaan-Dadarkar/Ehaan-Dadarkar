"""Tiny typesetter: turns text into SVG glyph paths from glyphs.json (Syne + IBM Plex Mono, both OFL).
Text renders identically everywhere GitHub shows the image, with no web fonts. Pure Python, no deps."""
import json, os

_G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "glyphs.json"), encoding="utf-8"))


def width(font, text, size, track=0.0):
    f = _G[font]; s = size / f["upm"]; adv = 0
    for ch in text:
        g = f["glyphs"].get(ch) or f["glyphs"][" "]
        adv += g[0]
    return adv * s + track * max(len(text) - 1, 0)


class Doc:
    def __init__(self, W, H, label):
        self.W, self.H, self.label = W, H, label
        self.used, self.body, self.defs = set(), [], []

    def add(self, s):
        self.body.append(s)

    def text(self, font, text, x, y, size, fill, track=0.0, anchor="start", skew=0, opacity=None, extra="", cls=None):
        if cls: extra += f' class="{cls}"'
        f = _G[font]; s = size / f["upm"]
        w = width(font, text, size, track)
        if anchor == "end": x -= w
        elif anchor == "middle": x -= w / 2
        uses, cx = [], 0.0
        for ch in text:
            g = f["glyphs"].get(ch) or f["glyphs"][" "]
            if g[1]:
                gid = f"{font}{ord(ch)}"; self.used.add((font, ch, gid))
                uses.append(f'<use xlink:href="#{gid}" x="{cx:.0f}"/>')
            cx += g[0] + track / s
        tf = f"translate({x:.1f} {y:.1f})" + (f" skewX({skew})" if skew else "") + f" scale({s:.5f} {-s:.5f})"
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<g transform="{tf}" fill="{fill}"{op}{extra}>{"".join(uses)}</g>')
        return w

    def svg(self):
        glyphs = "".join(f'<path id="{gid}" d="{_G[font]["glyphs"][ch][1]}"/>' for font, ch, gid in sorted(self.used))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}" role="img" aria-label="{self.label}">'
                f'<title>{self.label}</title><defs>{glyphs}{"".join(self.defs)}</defs>' + "\n".join(self.body) + "</svg>\n")


# Design tokens: the portfolio's type, accents and pixel marks, on GitHub's own light and dark surfaces
# so the cards sit flush with github.com in either theme.
THEMES = {
    "light": dict(paper="#FFFFFF", ink="#1F2328", muted="#59636E", faint="#818B98", ascii="#D1D9E0",
                  rule="#D1D9E0", accent="#C47A45", blue="#3B78C9", mark="#EBD5C1", chip="#F6F8FA"),
    "dark":  dict(paper="#0D1117", ink="#F0F6FC", muted="#9198A1", faint="#656C76", ascii="#262C36",
                  rule="#3D444D", accent="#D58B56", blue="#6A9FE3", mark="#4A3423", chip="#151B23"),
}

# Each image carries its own phone layout: elements tagged "d" show on wide screens, "m" on narrow ones.
# The query reads the image's own rendered width, so it works wherever GitHub shows the image
# (desktop, mobile web, the GitHub app), with no width queries in the README itself.
BREAK = 600
RESPONSIVE_CSS = f"<style>.m{{display:none}}@media (max-width:{BREAK}px){{.d{{display:none}}.m{{display:inline}}}}</style>"
