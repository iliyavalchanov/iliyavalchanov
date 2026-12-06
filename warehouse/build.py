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
SLAB = (-1.5, 63.6, -1.5, 10.8)
SLAB_DEPTH = 14
TRUCK = 54.3
FORK_START, FORK_END = 0.3, 52.05

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

LOGO_W = 473
LOGO = [
    (True, "M150.034 69.4172V66.54H158.264V69.4172C158.264 73.1643 160.338 76.1085 165.156 76.1085C169.973 76.1085 171.981 73.3651 171.981 69.0827V34.2883H180.546V69.5511C180.546 78.1827 174.523 84.071 165.223 84.071C155.186 84.071 150.034 77.8482 150.034 69.4172ZM212.246 50.1465H220.409V83.2012H212.848L212.246 78.785C210.238 81.9298 205.956 84.071 201.54 84.071C193.912 84.071 189.429 78.9188 189.429 70.8224V50.1465H197.592V67.9452C197.592 74.2349 200.068 76.7776 204.618 76.7776C209.77 76.7776 212.246 73.7665 212.246 67.4768V50.1465ZM237.004 83.2012H228.841V50.1465H236.335L237.004 54.0274C238.677 51.284 242.022 49.1428 246.773 49.1428C251.792 49.1428 255.271 51.6186 257.011 55.4326C258.683 51.6186 262.564 49.1428 267.583 49.1428C275.612 49.1428 280.029 53.9605 280.029 61.5885V83.2012H271.932V63.7297C271.932 58.9789 269.389 56.5032 265.509 56.5032C261.561 56.5032 258.55 59.0458 258.55 64.4657V83.2012H250.386V63.6628C250.386 59.0458 247.911 56.5701 244.03 56.5701C240.149 56.5701 237.004 59.1127 237.004 64.4657V83.2012ZM297.878 84.071C290.853 84.071 286.57 79.9894 286.57 73.7665C286.57 67.6775 290.986 63.8635 298.815 63.2613L308.718 62.5253V61.7892C308.718 57.3061 306.042 55.4995 301.893 55.4995C297.075 55.4995 294.399 57.5068 294.399 60.9863H287.44C287.44 53.8267 293.328 49.1428 302.295 49.1428C311.194 49.1428 316.681 53.9605 316.681 63.1275V83.2012H309.521L308.919 78.3166C307.514 81.7291 303.031 84.071 297.878 84.071ZM300.555 77.9151C305.573 77.9151 308.785 74.904 308.785 69.8187V68.079L301.893 68.6143C296.808 69.0827 294.867 70.7555 294.867 73.432C294.867 76.443 296.875 77.9151 300.555 77.9151ZM347.754 35.6934V80.257H370.37V83.2012H344.542V35.6934H347.754ZM385.9 84.0041C379.008 84.0041 375.06 80.1901 375.06 74.7033C375.06 68.815 379.61 65.0679 387.104 64.4657L398.145 63.5959V62.3914C398.145 55.1649 393.863 53.0906 388.777 53.0906C382.822 53.0906 379.276 55.9009 379.276 60.5848H376.198C376.198 54.2951 381.283 50.2803 388.844 50.2803C395.736 50.2803 401.223 53.6259 401.223 61.9231V83.2012H398.747L398.145 77.1791C395.937 81.5284 391.454 84.0041 385.9 84.0041ZM386.301 81.2607C393.863 81.2607 398.145 75.7739 398.145 67.8783V66.1385L387.372 67.0084C380.882 67.5437 378.138 70.6886 378.138 74.6364C378.138 79.0526 381.484 81.2607 386.301 81.2607ZM413.451 83.2012H410.975V34.8905H414.053V58.0421C416.395 52.823 420.811 50.2803 426.499 50.2803C435.933 50.2803 441.286 57.6407 441.286 67.1422C441.286 76.6438 435.933 84.0041 426.499 84.0041C420.945 84.0041 416.328 81.4615 413.919 75.9746L413.451 83.2012ZM414.12 67.1422C414.12 75.3055 418.469 81.1938 426.164 81.1938C433.792 81.1938 438.141 75.3055 438.141 67.1422C438.141 59.0458 433.792 53.0906 426.164 53.0906C418.469 53.0906 414.12 59.0458 414.12 67.1422ZM446.193 74.5026H449.204C449.204 78.6511 452.282 81.1938 457.234 81.1938C462.654 81.1938 465.999 78.785 465.999 74.8371C465.999 71.6923 464.46 70.0864 460.312 69.0158L454.892 67.6106C449.405 66.2054 446.795 63.1275 446.795 59.1796C446.795 53.8267 451.212 50.2803 457.836 50.2803C464.46 50.2803 468.609 53.8267 468.81 59.648H465.799C465.598 55.4995 462.654 53.0906 457.836 53.0906C452.684 53.0906 449.873 55.2318 449.873 59.1796C449.873 61.9231 451.747 63.8635 455.628 64.8672L460.981 66.2724C466.601 67.7444 469.077 70.354 469.077 74.8371C469.077 80.3239 464.393 84.0041 457.368 84.0041C450.543 84.0041 446.193 80.3239 446.193 74.5026Z"),
    (True, "M0 28.3448L0 90.614C0 106.267 12.6896 118.957 28.343 118.957H90.6122C106.266 118.957 118.955 106.267 118.955 90.614V28.3448C118.955 12.6914 106.266 0.00180817 90.6122 0.00180817H28.343C12.6896 0.00180817 0 12.6914 0 28.3448Z"),
    (False, "M46.5488 27.5312C52.2057 27.5314 56.792 32.1175 56.792 37.7744V46.124C56.1849 46.3579 55.5739 46.5957 54.9658 46.835C50.6226 48.5437 46.21 50.4043 44.1318 51.4707L44.0986 51.4873L44.0674 51.5059C41.8516 52.7458 40.1709 54.063 39.3945 55.5918C38.9701 56.4276 38.8024 57.3553 39.0098 58.3008C39.2096 59.2115 39.7129 59.939 40.2686 60.4971C41.3325 61.5656 42.926 62.3483 44.5186 62.96C46.1526 63.5875 48.047 64.1279 49.9453 64.6094V64.6104C50.8232 64.8583 51.4841 65.0441 51.9912 65.2207C52.2318 65.3045 52.3942 65.3708 52.499 65.4219C52.4997 65.4233 52.5012 65.4253 52.502 65.4268C52.5637 65.5506 52.6433 65.7399 52.7412 66.0088C52.9384 66.5503 53.1532 67.2606 53.4004 68.1162C53.8776 69.768 54.4626 71.9137 55.1846 73.7598C55.548 74.6888 55.974 75.6175 56.4824 76.418C56.975 77.1934 57.6511 78.0205 58.585 78.5293C59.6292 79.0982 60.8293 79.1757 62.0049 78.6729C63.0652 78.2192 63.9795 77.3496 64.7969 76.2852L64.832 76.2402L64.8623 76.1943L65.2021 75.6875C67.8359 71.6673 69.6652 66.8851 71.2998 62.3877H80.9688C86.6255 62.3878 91.2117 66.9731 91.2119 72.6299V86.6025C91.2118 92.2408 86.6412 96.8123 81.0029 96.8125H66.9971C61.3587 96.8125 56.7872 92.2409 56.7871 86.6025V86.3545C56.6871 91.9063 52.1577 96.3759 46.582 96.376H32.5762C26.9379 96.3759 22.3673 91.8053 22.3672 86.167V72.1611C22.3672 66.5488 26.8957 61.9952 32.498 61.9531C26.8958 61.911 22.3674 57.3592 22.3672 51.7471V37.7402C22.3674 32.1021 26.938 27.5314 32.5762 27.5312H46.5488ZM42.5107 54.9932L42.7578 54.79C42.7878 54.7661 42.8188 54.7428 42.8496 54.7188C42.7308 54.8114 42.6176 54.9024 42.5107 54.9932ZM87.4053 20.7148C93.0619 20.7152 97.6474 25.3013 97.6475 30.958V44.9307C97.6474 50.569 93.0768 55.1395 87.4385 55.1396H73.9141C74.1277 54.5028 74.3325 53.8573 74.5146 53.2178C74.9997 51.5141 75.3859 49.6602 75.2959 47.9854C75.2034 46.2654 74.5711 44.3978 72.6973 43.3232C70.9813 42.3396 68.704 42.3224 66.0684 42.8896L66.0225 42.8994L65.9766 42.9111C65.2676 43.0984 64.3232 43.398 63.2227 43.7715V30.9248C63.2227 25.2864 67.7942 20.7148 73.4326 20.7148H87.4053ZM45.9092 52.8672L45.9062 52.8682C46.1603 52.7472 46.4361 52.6213 46.7295 52.4873C46.4372 52.6209 46.1625 52.7466 45.9092 52.8672Z"),
]

HEADLINES = [
    "AI writes 100% of my code. I approve what matters.",
    "AI runs about 80% of our own company.",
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
        "wheel": "#07090c", "hub": "#6b7485", "logo": "#05070d", "lamp": "#ffb020",
    },
    "light": {
        "text": "#1f2328", "muted": "#656d76", "accent": "#9a6700",
        "slab": "#f2efe4", "slab_left": "#dedac9", "slab_right": "#cfcab7", "slab_edge": "#c5c0ac",
        "slot": "#dcd7c6", "aisle": "#e9e5d7", "line": "#d4a000", "floor_text": "#aaa48f",
        "crates": ["#f0cf7a", "#e8b548", "#dc9a22", "#c97f0a"], "pallet": "#8a6a3a",
        "lift": "#f26a12", "lift_dark": "#2b3038", "fork": "#4a5261",
        "box": "#ffffff", "cab": "#1f2a44", "glass": "#b9cdea", "chassis": "#2b3038",
        "wheel": "#15181d", "hub": "#9aa3b2", "logo": "#05070d", "lamp": "#f59e0b",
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
    cargo, roof = 6.6, 50
    c0, c1 = i + cargo + 0.12, i + cargo + 1.45
    out = [box(i, c1, j - 0.85, j + 0.85, 3, 6, t["chassis"])]
    out.append(box(i, i + cargo, j - 0.9, j + 0.9, 6, roof, t["box"], left=0.86, right=0.7))
    out.append(poly([P(i, j + 0.9, 13), P(i + cargo, j + 0.9, 13), P(i + cargo, j + 0.9, 9.5), P(i, j + 0.9, 9.5)], t["line"]))
    scale = 84 / LOGO_W
    lx, ly = P(i + 0.5, j + 0.9, 41)
    marks = "".join(f'<path d="{d}" fill="{t["logo"] if ink else "#ffffff"}"/>' for ink, d in LOGO)
    out.append(f'<g transform="matrix({scale:.4f},{scale / 2:.4f},0,{scale:.4f},{lx:.1f},{ly:.1f})">{marks}</g>')
    out.append(box(c0, c1, j - 0.85, j + 0.85, 6, 33, t["cab"]))
    out.append(poly([P(c1, j - 0.7, 30), P(c1, j + 0.7, 30), P(c1, j + 0.7, 19), P(c1, j - 0.7, 19)], shade(t["glass"], 0.82)))
    out.append(poly([P(c0 + 0.3, j + 0.85, 30), P(c1 - 0.15, j + 0.85, 30), P(c1 - 0.15, j + 0.85, 20), P(c0 + 0.3, j + 0.85, 20)], t["glass"]))
    out.append(poly([P(c1, j + 0.45, 13), P(c1, j + 0.75, 13), P(c1, j + 0.75, 9.5), P(c1, j + 0.45, 9.5)], "#fff3b0"))
    out.append(poly([P(c1, j - 0.75, 13), P(c1, j - 0.45, 13), P(c1, j - 0.45, 9.5), P(c1, j - 0.75, 9.5)], "#fff3b0"))
    for wi in (i + 0.8, i + 1.75, c0 + 0.7):
        out.append(wheel(wi, j + 0.87, 5, 5, t))
    bx, by = P(c0 + 0.5, j, 35.5)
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
            f'textLength="{length}" lengthAdjust="spacing" fill="{t["accent"]}" opacity="{1 if k == 0 else 0}">{line}'
            f'<animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{show}" values="{vis}"/></text>'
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
