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

    def text(self, font, text, x, y, size, fill, track=0.0, anchor="start", skew=0, opacity=None, extra=""):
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


# Design tokens, taken from ehaan.is-a.dev
THEMES = {
    "light": dict(paper="#F6F5F1", ink="#141410", muted="#6E6C64", faint="#9C998F", ascii="#D3CFC4",
                  rule="#DDD9CF", accent="#C47A45", blue="#3B78C9", mark="#EBD5C1", chip="#EFEDE6"),
    "dark":  dict(paper="#15140F", ink="#EEEBE3", muted="#9A978D", faint="#6F6C63", ascii="#35332D",
                  rule="#2E2C26", accent="#D58B56", blue="#6A9FE3", mark="#4A3423", chip="#1D1C17"),
}
