#!/usr/bin/env python3
"""Draw a year of GitHub contributions as a warehouse. One stack is one day."""
import argparse
import datetime
import json
import math
import os
import sys
import urllib.request

W, H = 1280, 744
A, B = 15.0, 7.5
OX, OY = 250.0, 132.0
CRATE = 9.0
PALLET = 2.5
HALF = 0.40
LANE = 8.85
MAX_CRATES = 8
SLAB = (-1.5, 63.0, -1.5, 10.8)
SLAB_DEPTH = 14
TRUCK = 54.3
FORK_START, FORK_END = 0.3, 52.05

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

HEADLINES = [
    "AI writes 100% of my code. I approve what matters.",
    "I run about 10 Claude Code sessions at once.",
    "We build software and AI agents inside factories.",
    "So my commit history is a warehouse.",
]

THEMES = {
    "dark": {
        "text": "#e6edf3", "muted": "#8b949e", "accent": "#ffe27a",
        "slab": "#151b27", "slab_left": "#0f141d", "slab_right": "#0b0f16", "slab_edge": "#2a3445",
        "slot": "#222b3a", "aisle": "#111722", "line": "#f5c518", "floor_text": "#3d4a60",
        "crates": ["#a08d4b", "#c9af56", "#ecd163", "#ffe680"], "pallet": "#51452a",
        "lift": "#ff7a1a", "lift_dark": "#3b4353", "fork": "#6b7587",
        "box": "#dfe5ee", "cab": "#33456e", "glass": "#a9c1e8", "chassis": "#1c222d",
        "wheel": "#07090c", "hub": "#6b7485", "logo": "#1b2333", "lamp": "#ffb020",
    },
    "light": {
        "text": "#1f2328", "muted": "#656d76", "accent": "#9a6700",
        "slab": "#f2efe4", "slab_left": "#dedac9", "slab_right": "#cfcab7", "slab_edge": "#c5c0ac",
        "slot": "#dcd7c6", "aisle": "#e9e5d7", "line": "#d4a000", "floor_text": "#aaa48f",
        "crates": ["#f0cf7a", "#e8b548", "#dc9a22", "#c97f0a"], "pallet": "#8a6a3a",
        "lift": "#f26a12", "lift_dark": "#2b3038", "fork": "#4a5261",
        "box": "#ffffff", "cab": "#1f2a44", "glass": "#b9cdea", "chassis": "#2b3038",
        "wheel": "#15181d", "hub": "#9aa3b2", "logo": "#1f2a44", "lamp": "#f59e0b",
    },
}

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
restrictedContributionsCount contributionCalendar{totalContributions
weeks{contributionDays{date contributionCount weekday}}}}}}"""


def fetch(login, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "User-Agent": "warehouse"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]


def compact(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return str(n)


def summarize(cc):
    weeks = cc["contributionCalendar"]["weeks"][-53:]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = cc["contributionCalendar"]["totalContributions"]
    peak = max(days, key=lambda d: d["contributionCount"])
    streak = best = 0
    for d in days:
        streak = streak + 1 if d["contributionCount"] else 0
        best = max(best, streak)
    weekend = sum(d["contributionCount"] for d in days if d["weekday"] in (0, 6))
    active = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    cuts = [active[int(len(active) * q)] for q in (0.25, 0.5, 0.75)] if active else [1, 1, 1]
    return {
        "weeks": weeks, "total": total, "peak": peak, "streak": best,
        "weekend": round(100 * weekend / total) if total else 0,
        "private": round(100 * cc.get("restrictedContributionsCount", 0) / total) if total else 0,
        "cuts": cuts,
    }


def P(i, j, z=0.0):
    return OX + (i - j) * A, OY + (i + j) * B - z


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def poly(points, fill, extra=""):
    return f'<polygon points="{pts(points)}" fill="{fill}" stroke="{fill}" stroke-width=".6" stroke-linejoin="round"{extra}/>'


def shade(color, f):
    r, g, b = (int(color[k:k + 2], 16) for k in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c * f))) for c in (r, g, b))


def box(i0, i1, j0, j1, z0, z1, color, top=1.0, left=0.8, right=0.62):
    return (
        poly([P(i0, j1, z1), P(i1, j1, z1), P(i1, j1, z0), P(i0, j1, z0)], shade(color, left))
        + poly([P(i1, j0, z1), P(i1, j1, z1), P(i1, j1, z0), P(i1, j0, z0)], shade(color, right))
        + poly([P(i0, j0, z1), P(i1, j0, z1), P(i1, j1, z1), P(i0, j1, z1)], shade(color, top))
    )


def rel(di, dj, z=0.0):
    return (di - dj) * A, (di + dj) * B - z


def rel_box(h, z0, z1, color, left=0.8, right=0.62):
    def face(points, fill):
        return f'<polygon points="{pts(points)}" fill="{fill}" stroke="{fill}" stroke-width=".6" stroke-linejoin="round"/>'
    return (
        face([rel(-h, h, z1), rel(h, h, z1), rel(h, h, z0), rel(-h, h, z0)], shade(color, left))
        + face([rel(h, -h, z1), rel(h, h, z1), rel(h, h, z0), rel(h, -h, z0)], shade(color, right))
        + face([rel(-h, -h, z1), rel(h, -h, z1), rel(h, h, z1), rel(-h, h, z1)], color)
    )


def wheel(i, j, z, r, t):
    x, y = P(i, j, z)
    return (f'<g transform="matrix(1,.5,0,1,{x:.1f},{y:.1f})"><circle r="{r}" fill="{t["wheel"]}"/>'
            f'<circle r="{r * 0.42:.1f}" fill="{t["hub"]}"/></g>')


def floor_text(text, i, j, t, size=12.5, spacing=1.5):
    x, y = P(i, j)
    return (f'<text transform="matrix(.88,.44,-.88,.44,{x:.1f},{y:.1f})" font-family="{MONO}" font-size="{size}" '
            f'letter-spacing="{spacing}" fill="{t["floor_text"]}">{text}</text>')


def crates_for(count):
    return min(MAX_CRATES, max(1, math.ceil(math.log2(count + 1))))


def level_for(count, cuts):
    return sum(count > c for c in cuts)


def defs(t):
    out = ['<defs>']
    out.append(f'<polygon id="slot" points="{pts([rel(-HALF, -HALF), rel(HALF, -HALF), rel(HALF, HALF), rel(-HALF, HALF)])}" '
               f'fill="none" stroke="{t["slot"]}" stroke-width="1"/>')
    out.append(f'<g id="pal">{rel_box(HALF + 0.05, 0, PALLET, t["pallet"])}</g>')
    for n, color in enumerate(t["crates"]):
        strap = shade(color, 0.5)
        l0, l1 = rel(-HALF, HALF, CRATE * 0.5), rel(HALF, HALF, CRATE * 0.5)
        r0, r1 = rel(HALF, -HALF, CRATE * 0.5), rel(HALF, HALF, CRATE * 0.5)
        out.append(
            f'<g id="c{n}">{rel_box(HALF, 0, CRATE - 0.8, color)}'
            f'<path d="M{l0[0]:.1f} {l0[1]:.1f}L{l1[0]:.1f} {l1[1]:.1f}M{r0[0]:.1f} {r0[1]:.1f}L{r1[0]:.1f} {r1[1]:.1f}" '
            f'stroke="{strap}" stroke-width=".7" opacity=".55" fill="none"/></g>')
    out.append('</defs>')
    return "".join(out)


def floor(t, weeks):
    i0, i1, j0, j1 = SLAB
    out = []
    out.append(poly([P(i0, j1), P(i1, j1), P(i1, j1, -SLAB_DEPTH), P(i0, j1, -SLAB_DEPTH)], t["slab_left"]))
    out.append(poly([P(i1, j0), P(i1, j1), P(i1, j1, -SLAB_DEPTH), P(i1, j0, -SLAB_DEPTH)], t["slab_right"]))
    out.append(f'<polygon points="{pts([P(i0, j0), P(i1, j0), P(i1, j1), P(i0, j1)])}" fill="{t["slab"]}" '
               f'stroke="{t["slab_edge"]}" stroke-width="1" stroke-linejoin="round"/>')
    a0, a1 = 7.55, 10.15
    out.append(poly([P(i0 + 0.6, a0), P(i1 - 0.6, a0), P(i1 - 0.6, a1), P(i0 + 0.6, a1)], t["aisle"]))
    for j in (a0, a1):
        (x0, y0), (x1, y1) = P(i0 + 0.6, j), P(i1 - 0.6, j)
        out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{t["line"]}" stroke-width="1.6" opacity=".7"/>')
    (x0, y0), (x1, y1) = P(i0 + 1.2, LANE), P(TRUCK - 1.0, LANE)
    out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{t["line"]}" stroke-width="1.2" '
               f'stroke-dasharray="9 9" opacity=".35"/>')
    bay = [P(TRUCK - 0.5, 7.8), P(i1 - 0.9, 7.8), P(i1 - 0.9, 9.9), P(TRUCK - 0.5, 9.9)]
    out.append(f'<polygon points="{pts(bay)}" fill="none" stroke="{t["line"]}" stroke-width="1.4" stroke-dasharray="5 4" opacity=".7"/>')
    out.append(floor_text("DOCK 01", TRUCK + 0.6, 7.32, t))
    month = None
    for wi, week in enumerate(weeks):
        end = datetime.date.fromisoformat(week["contributionDays"][-1]["date"])
        if month is not None and end.month != month and wi < len(weeks) - 2:
            out.append(floor_text(end.strftime("%b").upper(), wi - 0.35, 7.32, t))
        month = end.month
        for d in week["contributionDays"]:
            x, y = P(wi, d["weekday"])
            out.append(f'<use href="#slot" x="{x:.1f}" y="{y:.1f}"/>')
    return "".join(out)


def stacks(t, s):
    out = []
    for wi, week in enumerate(s["weeks"]):
        cells = []
        for d in week["contributionDays"]:
            c = d["contributionCount"]
            if not c:
                continue
            x, y = P(wi, d["weekday"])
            lvl = level_for(c, s["cuts"])
            cells.append(f'<use href="#pal" x="{x:.1f}" y="{y:.1f}"/>')
            for k in range(crates_for(c)):
                cells.append(f'<use href="#c{lvl}" x="{x:.1f}" y="{y - PALLET - k * CRATE:.1f}"/>')
        if cells:
            out.append(f'<g class="wk" style="animation-delay:{0.25 + wi * 0.032:.2f}s">{"".join(cells)}</g>')
    return "".join(out)


def today_marker(t, s):
    wi = len(s["weeks"]) - 1
    d = s["weeks"][-1]["contributionDays"][-1]
    z = PALLET + crates_for(d["contributionCount"]) * CRATE if d["contributionCount"] else 0
    x, y = P(wi, d["weekday"], z + 12)
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="1.8s" repeatCount="indefinite"/>'
            f'<polygon points="{x - 5:.1f},{y - 8:.1f} {x + 5:.1f},{y - 8:.1f} {x:.1f},{y:.1f}" fill="{t["accent"]}"/>'
            f'<text x="{x + 10:.1f}" y="{y - 5:.1f}" font-family="{MONO}" font-size="14.5" fill="{t["accent"]}">today</text></g>')


def forklift(t):
    f, j = FORK_START, LANE
    body = [
        box(f, f + 1.25, j - 0.42, j + 0.42, 3, 13, t["lift"]),
        box(f, f + 0.3, j - 0.42, j + 0.42, 13, 16, shade(t["lift"], 0.85)),
    ]
    for pi, pj in ((f + 0.12, j - 0.38), (f + 1.08, j - 0.38), (f + 0.12, j + 0.34), (f + 1.08, j + 0.34)):
        body.append(box(pi, pi + 0.07, pj, pj + 0.05, 13, 26, t["lift_dark"]))
    body.append(box(f + 0.04, f + 1.22, j - 0.44, j + 0.44, 26, 27.6, t["lift_dark"]))
    body.append(wheel(f + 0.24, j + 0.43, 3.3, 3.3, t))
    body.append(wheel(f + 1.0, j + 0.43, 3.3, 3.3, t))
    for mj in (j - 0.34, j + 0.22):
        body.append(box(f + 1.3, f + 1.4, mj, mj + 0.12, 0, 31, t["lift_dark"]))
    for mj in (j - 0.3, j + 0.18):
        body.append(box(f + 1.4, f + 2.28, mj, mj + 0.12, 3.2, 4.4, t["fork"]))
    cx, cy = P(f + 1.84, j, 4.4)
    load = (f'<g><animate attributeName="opacity" dur="27s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="0;.62;.985" values="1;0;1"/><use href="#c3" x="{cx:.1f}" y="{cy:.1f}"/></g>')
    dx, dy = (FORK_END - FORK_START) * A, (FORK_END - FORK_START) * B
    move = (f'<animateTransform attributeName="transform" type="translate" dur="27s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="0;.03;.6;.64;.97;1" values="0 0;0 0;{dx:.1f} {dy:.1f};{dx:.1f} {dy:.1f};0 0;0 0" '
            f'keySplines="0 0 1 1;.45 0 .25 1;0 0 1 1;.45 0 .25 1;0 0 1 1"/>')
    return f'<g id="lift">{move}{"".join(body)}{load}</g>'


def truck(t):
    i, j = TRUCK, LANE
    out = [box(i, i + 6.95, j - 0.85, j + 0.85, 3, 6, t["chassis"])]
    out.append(box(i, i + 5.5, j - 0.9, j + 0.9, 6, 46, t["box"], left=0.86, right=0.7))
    out.append(poly([P(i, j + 0.9, 13), P(i + 5.5, j + 0.9, 13), P(i + 5.5, j + 0.9, 9.5), P(i, j + 0.9, 9.5)], t["line"]))
    lx, ly = P(i + 0.5, j + 0.9, 23)
    out.append(f'<text transform="matrix(1,.5,0,1,{lx:.1f},{ly:.1f})" font-family="{SANS}" font-size="11.5" font-weight="700" '
               f'letter-spacing="1.2" fill="{t["logo"]}">JUMA LABS</text>')
    c0, c1 = i + 5.62, i + 6.95
    out.append(box(c0, c1, j - 0.85, j + 0.85, 6, 31, t["cab"]))
    out.append(poly([P(c1, j - 0.7, 28), P(c1, j + 0.7, 28), P(c1, j + 0.7, 17), P(c1, j - 0.7, 17)], shade(t["glass"], 0.82)))
    out.append(poly([P(c0 + 0.3, j + 0.85, 28), P(c1 - 0.15, j + 0.85, 28), P(c1 - 0.15, j + 0.85, 18), P(c0 + 0.3, j + 0.85, 18)], t["glass"]))
    out.append(poly([P(c1, j + 0.45, 12.5), P(c1, j + 0.75, 12.5), P(c1, j + 0.75, 9.5), P(c1, j + 0.45, 9.5)], "#fff3b0"))
    out.append(poly([P(c1, j - 0.75, 12.5), P(c1, j - 0.45, 12.5), P(c1, j - 0.45, 9.5), P(c1, j - 0.75, 9.5)], "#fff3b0"))
    for wi in (i + 0.8, i + 1.75, i + 6.3):
        out.append(wheel(wi, j + 0.87, 5, 5, t))
    bx, by = P(c0 + 0.5, j, 33.5)
    out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.6" fill="{t["lamp"]}"><animate attributeName="opacity" '
               f'values="1;.15;1" dur="1.4s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def headline(t):
    x, y, size = 56, 562, 20
    cycle = 5.5 * len(HEADLINES)
    typing, erase = 1.5 / cycle, 0.3 / cycle
    out = []
    for k, line in enumerate(HEADLINES):
        length = round(len(line) * size * 0.602, 1)
        s, e = k / len(HEADLINES), (k + 1) / len(HEADLINES)
        times = [0, s, s + typing, e - erase, e, 1]
        widths = [0, 0, length, length, 0, 0]
        if k == 0:
            times, widths = times[1:], widths[1:]
        if k == len(HEADLINES) - 1:
            times, widths = times[:-1], widths[:-1]
        fmt = lambda values: ";".join(f"{v:.4f}".rstrip("0").rstrip(".") or "0" for v in values)
        kt = fmt(times)
        shown = [(0, 0), (s, 1), (e, 0)]
        if k == 0:
            shown = shown[1:]
        if k == len(HEADLINES) - 1:
            shown = shown[:-1]
        show = fmt(v[0] for v in shown)
        vis = ";".join(str(v[1]) for v in shown)
        base = length if k == 0 else 0
        out.append(
            f'<clipPath id="t{k}"><rect x="{x}" y="{y - size}" width="{base}" height="{size + 8}">'
            f'<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" keyTimes="{kt}" '
            f'values="{";".join(str(v) for v in widths)}"/></rect></clipPath>'
            f'<text clip-path="url(#t{k})" x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="600" '
            f'textLength="{length}" lengthAdjust="spacing" fill="{t["accent"]}">{line}</text>'
            f'<rect x="{x + base + 3}" y="{y - size + 3}" width="9" height="{size}" fill="{t["accent"]}" opacity="{1 if k == 0 else 0}">'
            f'<animate attributeName="x" dur="{cycle}s" repeatCount="indefinite" keyTimes="{kt}" '
            f'values="{";".join(str(x + v + 3) for v in widths)}"/>'
            f'<animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{show}" values="{vis}"/>'
            f'</rect>')
    return "".join(out)


def captions(t, s):
    peak_day = datetime.date.fromisoformat(s["peak"]["date"])
    n = lambda v: f'<tspan fill="{t["accent"]}" font-weight="600">{v}</tspan>'
    lines = [f'{n(compact(s["total"]))} contributions in a year. I typed none of them.']
    if s["private"]:
        lines.append(f'{n(str(s["private"]) + "%")} of the crates are sealed. Private repos.')
    lines.append(f'Peak day: {n(s["peak"]["contributionCount"])} on {peak_day.strftime("%b")} {peak_day.day}. The agents did not sleep.')
    lines.append(f'Longest streak: {n(str(s["streak"]) + " days")}. Then someone had to approve.')
    lines.append(f'Weekend share: {n(str(s["weekend"]) + "%")}. Agents have no weekends.')
    out = []
    for k, line in enumerate(lines):
        out.append(f'<text x="{W - 56}" y="{68 + k * 31}" text-anchor="end" font-family="{MONO}" font-size="17.5" fill="{t["muted"]}">{line}</text>')
    out.append(f'<text x="54" y="644" font-family="{SANS}" font-size="78" font-weight="800" letter-spacing="-2" fill="{t["text"]}">{compact(s["total"])}</text>')
    out.append(f'<text x="56" y="676" font-family="{SANS}" font-size="19" fill="{t["text"]}">contributions in the last 12 months</text>')
    out.append(f'<text x="56" y="704" font-family="{MONO}" font-size="15" fill="{t["muted"]}">One stack is one day. More commits, more crates.</text>')
    return "".join(out)


def render(theme, s):
    t = THEMES[theme]
    peak_day = datetime.date.fromisoformat(s["peak"]["date"])
    title = (f'{s["total"]} GitHub contributions in the last 12 months, drawn as a warehouse. One stack of crates is one day. '
             f'Peak day: {s["peak"]["contributionCount"]} on {peak_day.strftime("%b")} {peak_day.day}.')
    style = ("@keyframes drop{from{opacity:.3;transform:translateY(-14px)}to{opacity:1;transform:translateY(0)}}"
             ".wk{animation:drop .6s cubic-bezier(.2,.8,.2,1) both}"
             "@media (prefers-reduced-motion:reduce){.wk{animation:none}}")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}">'
        f'<title>{title}</title><style>{style}</style>{defs(t)}'
        f'{floor(t, s["weeks"])}{stacks(t, s)}{today_marker(t, s)}{forklift(t)}{truck(t)}{headline(t)}{captions(t, s)}</svg>\n'
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="JSON file with a contributionsCollection, in place of the GitHub API")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
    args = ap.parse_args()
    if args.data:
        with open(args.data, encoding="utf8") as f:
            cc = json.load(f)
    else:
        token, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_LOGIN")
        if not token or not login:
            sys.exit("Set GITHUB_TOKEN and GH_LOGIN, or pass --data.")
        cc = fetch(login, token)
    s = summarize(cc)
    os.makedirs(args.out, exist_ok=True)
    for theme in THEMES:
        path = os.path.join(args.out, f"warehouse-{theme}.svg")
        with open(path, "w", encoding="utf8") as f:
            f.write(render(theme, s))
        print(f"{path}: {s['total']} contributions, {os.path.getsize(path) // 1024} KB")


if __name__ == "__main__":
    main()
