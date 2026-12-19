#!/usr/bin/env python3
"""Generate the live GitHub activity panel (light + dark) from real GitHub data, then combine it with the
open source panel into assets/plates-{light,dark}.svg (each with its own phone layout). No third-party widgets.
Local: python3 generate_contributions.py (uses gh auth). CI: GH_TOKEN env."""
import json, os, subprocess, urllib.request
from ptype import Doc, THEMES, RESPONSIVE_CSS

USER = os.environ.get("GITHUB_USER", "Ehaan-Dadarkar")
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""


def fetch():
    token = os.environ.get("GH_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                     "User-Agent": "profile-readme-generator"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-F", f"login={USER}"],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


RAMPS = {"light": ["#EFF2F5", "#E4C3A6", "#D49A6C", "#C47A45", "#1F2328"],
         "dark":  ["#151B23", "#4E3625", "#83573A", "#D58B56", "#F0F6FC"]}

def level(n):
    return 0 if n == 0 else 1 if n <= 2 else 2 if n <= 5 else 3 if n <= 9 else 4


def activity(theme, weeks, total):
    t, ramp = THEMES[theme], RAMPS[theme]
    W, H, pad = 440, 252, 28
    cell, gap = 5.6, 1.6
    d = Doc(W, H, f"{total:,} GitHub contributions in the last 12 months")
    d.add(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{t["paper"]}" stroke="{t["rule"]}"/>')
    d.add(f'<rect class="d" x="{pad}" y="32" width="7" height="7" fill="{t["ink"]}"/>')
    d.add(f'<rect class="m" x="{pad}" y="28" width="14" height="14" fill="{t["ink"]}"/>')
    d.text("mono", "GITHUB ACTIVITY", pad + 16, 40, 11, t["muted"], track=2.4, cls="d")
    d.text("mono", "12 MO", W - pad, 40, 11, t["faint"], track=2.4, anchor="end", cls="d")
    d.text("mono", "GITHUB ACTIVITY", pad + 26, 43, 22, t["muted"], track=2.2, cls="m")
    w = d.text("syne700", f"{total:,}", pad - 3, 112, 60, t["ink"], track=-1)
    d.text("mono", "contributions", pad + w + 8, 112, 12, t["muted"], cls="d")
    d.text("mono", "contributions", pad + w + 10, 110, 22, t["muted"], cls="m")
    x0, y0 = pad, 140
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            d.add(f'<rect x="{x0 + x*(cell+gap):.1f}" y="{y0 + day["weekday"]*(cell+gap):.1f}" width="{cell}" height="{cell}" '
                  f'fill="{ramp[level(day["contributionCount"])]}"><title>{day["date"]}: {day["contributionCount"]}</title></rect>')
    d.add(f'<rect x="{pad}" y="203" width="{W-2*pad}" height="1" fill="{t["rule"]}"/>')
    d.text("mono", "LIVE GITHUB DATA, REGENERATED DAILY", pad, 229, 10.5, t["muted"], track=1.6, cls="d")
    d.text("mono", "LIVE · DAILY", pad, 236, 20, t["muted"], track=1.6, cls="m")
    for i, c in enumerate(ramp):
        d.add(f'<rect x="{W - pad - (5 - i) * 9 + 1.6:.1f}" y="221" width="7" height="7" fill="{c}"/>')
    d.defs.append(RESPONSIVE_CSS)
    path = os.path.join(A, f"activity-{theme}.svg")
    open(path, "w", encoding="utf-8").write(d.svg())
    print(f"wrote {path}: {total} contributions, {len(weeks)} weeks")


def _inner(path, prefix):
    s = open(path, encoding="utf-8").read()
    s = s[s.index(">") + 1:s.rindex("</svg>")]
    s = s[s.index("</title>") + 8:] if "</title>" in s else s
    # keep glyph ids unique when two panels share one file
    return s.replace('id="', f'id="{prefix}').replace('href="#', f'href="#{prefix}')


def combine(theme):
    a = _inner(os.path.join(A, f"activity-{theme}.svg"), "a")
    o = _inner(os.path.join(A, f"opensource-{theme}.svg"), "o")
    open(os.path.join(A, f"plates-{theme}.svg"), "w", encoding="utf-8").write(
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="896" height="252" '
        'viewBox="0 0 896 252" role="img" aria-label="GitHub activity and open source">'
        '<title>GitHub activity and open source: 5 merged pull requests into SurfSense</title>'
        f'<defs>{RESPONSIVE_CSS}</defs>'
        f'<svg x="0" y="0" width="440" height="252" viewBox="0 0 440 252">{a}</svg>'
        f'<svg x="456" y="0" width="440" height="252" viewBox="0 0 440 252">{o}</svg></svg>\n')
    print(f"wrote plates-{theme}.svg")


def render(weeks, total):
    for theme in THEMES:
        activity(theme, weeks, total)
        combine(theme)


def main():
    cal = fetch()["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    render(cal["weeks"], cal["totalContributions"])


if __name__ == "__main__":
    main()
