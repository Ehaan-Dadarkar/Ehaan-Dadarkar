#!/usr/bin/env python3
"""Generate assets/activity.svg from real GitHub data. No third-party widgets.
Local: python3 generate_contributions.py (uses gh auth). CI: GH_TOKEN env."""
import json, os, subprocess, urllib.request

USER = os.environ.get("GITHUB_USER", "Ehaan-Dadarkar")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "activity.svg")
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

RAMP = ["#2E1A52", "#5A00C6", "#7C3AED", "#A855F7", "#D946EF"]
def level(n):
    return 0 if n == 0 else 1 if n <= 2 else 2 if n <= 5 else 3 if n <= 9 else 4

def main():
    cal = fetch()["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks, total = cal["weeks"], cal["totalContributions"]
    W, H, pad = 440, 252, 28
    cell, gap = 5.6, 1.6
    grid_w = len(weeks) * (cell + gap) - gap
    x0, y0 = pad, 168
    F = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total:,} contributions in the last 12 months">',
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#120A24"/><stop offset="0.55" stop-color="#1D1136"/>'
        '<stop offset="1" stop-color="#3F008E"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" rx="10" fill="url(#g)" stroke="#2E1A52"/>',
        f'<text x="{pad}" y="44" font-family="{F}" font-size="13" font-weight="800" letter-spacing="3" fill="#A855F7">GITHUB ACTIVITY</text>',
        f'<text x="{pad-2}" y="112" font-family="{F}" font-size="64" font-weight="800" fill="#F5F3FF">{total:,}</text>',
        f'<text x="{pad}" y="140" font-family="{F}" font-size="15" fill="#A79FC4">contributions, last 12 months</text>',
        f'<line x1="{pad}" y1="156" x2="{W-pad}" y2="156" stroke="#2E1A52"/>',
    ]
    for x, week in enumerate(weeks):
        for d in week["contributionDays"]:
            parts.append(f'<rect x="{x0 + x*(cell+gap):.1f}" y="{y0 + d["weekday"]*(cell+gap):.1f}" width="{cell}" height="{cell}" rx="1.5" fill="{RAMP[level(d["contributionCount"])]}"><title>{d["date"]}: {d["contributionCount"]}</title></rect>')
    parts.append(f'<text x="{pad}" y="236" font-family="{F}" font-size="12" fill="#A79FC4">Live GitHub data, regenerated daily</text>')
    parts.append("</svg>")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(parts) + "\n")
    print(f"wrote {OUT}: {total} contributions, {len(weeks)} weeks")
    combine()


def _inner(path, prefix):
    s = open(path).read()
    s = s[s.index(">") + 1:s.rindex("</svg>")]
    return s.replace('id="g"', f'id="{prefix}g"').replace("url(#g)", f"url(#{prefix}g)")

def combine():
    a = _inner(os.path.join(os.path.dirname(OUT), "activity.svg"), "a")
    o = _inner(os.path.join(os.path.dirname(OUT), "opensource.svg"), "o")
    d = os.path.dirname(OUT)
    open(os.path.join(d, "plates-desktop.svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="896" height="252" viewBox="0 0 896 252" role="img" aria-label="GitHub activity and open source">'
        f'<svg x="0" y="0" width="440" height="252" viewBox="0 0 440 252">{a}</svg>'
        f'<svg x="456" y="0" width="440" height="252" viewBox="0 0 440 252">{o}</svg></svg>\n')
    open(os.path.join(d, "plates-mobile.svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="440" height="520" viewBox="0 0 440 520" role="img" aria-label="GitHub activity and open source">'
        f'<svg x="0" y="0" width="440" height="252" viewBox="0 0 440 252">{a}</svg>'
        f'<svg x="0" y="268" width="440" height="252" viewBox="0 0 440 252">{o}</svg></svg>\n')
    print("wrote plates-desktop.svg, plates-mobile.svg")

if __name__ == "__main__":
    main()
