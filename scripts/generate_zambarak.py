#!/usr/bin/env python3
"""
Zambarak (to'p) faollik jadvali generatori.

Zambarak jadvalning boshida (chap chetda) turadi va stvolini ko'tarib, faol
kataklarga yoy bo'ylab (tepadan uchib, yaqinlashganda pastlab) o't ochadi.
Yadro tegsa katak portlab yo'q bo'ladi.

Ishlatish:
  python generate_zambarak.py                       # rasmingizdagi demo ma'lumot
  GITHUB_TOKEN=ghp_xxx python generate_zambarak.py USERNAME
Natija: zambarak.svg
"""
import json
import math
import os
import sys
import urllib.request

# ---------- sozlamalar ----------
CELL, GAP = 16, 3
STEP = CELL + GAP
PAD_X, PAD_TOP = 76, 58
COLS, ROWS = 53, 7
CANNON_X = 38            # zambarak (jadvaldan chapda, qimirlamaydi)
BARREL_L = 26            # aylanish o'qidan stvol uchigacha
ARC_H = 65               # yadro yoyining balandligi (piksel)
FIRE_GAP = 1.3           # o'qlar orasidagi vaqt
SEC_PER_COL = 0.045      # yadro tezligi (kattaroq = sekinroq)
END_PAUSE = 1.8
TITLE = "Faollik"

BG = "#212830"
EMPTY = "#eef0f5"
LEVEL_COLOR = {1: "#9be9a8", 2: "#2ea44f", 3: "#2a8a43", 4: "#1e5f2f"}


# ---------- ma'lumot ----------
def demo_grid():
    g = [[0] * ROWS for _ in range(COLS)]
    for (c, r), lvl in {
        (37, 2): 4, (37, 3): 2, (37, 6): 2, (38, 4): 2,
        (47, 4): 2, (47, 5): 2, (48, 3): 2, (49, 1): 4,
        (49, 3): 4, (50, 6): 2,
    }.items():
        g[c][r] = lvl
    return g


def fetch_github(user, token):
    q = """query($u:String!){user(login:$u){contributionsCollection{
      contributionCalendar{weeks{contributionDays{contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    weeks = json.load(urllib.request.urlopen(req))["data"]["user"][
        "contributionsCollection"]["contributionCalendar"]["weeks"]
    counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"]]
    mx = max(counts) if counts else 1
    g = [[0] * ROWS for _ in range(COLS)]
    for c, w in enumerate(weeks[-COLS:]):
        for r, d in enumerate(w["contributionDays"]):
            n = d["contributionCount"]
            g[c][r] = 0 if n == 0 else min(4, 1 + int(3 * (n - 1) / max(mx, 1)))
    return g


# ---------- yordamchi ----------
def cell_xy(c, r):
    return PAD_X + c * STEP + CELL / 2, PAD_TOP + r * STEP + CELL / 2


def fr(t, dur):
    return f"{min(max(t / dur, 0), 1):.5f}"


# ---------- SVG ----------
def build(grid):
    targets = sorted(((c, r) for c in range(COLS) for r in range(ROWS) if grid[c][r]),
                     key=lambda p: (p[1], p[0]))
    cy0 = PAD_TOP + 3 * STEP + CELL / 2          # zambarak aylanish o'qi balandligi
    px0 = CANNON_X

    # --- har bir o'q uchun yoy ---
    shots = []
    t = 0.9
    gap = min(FIRE_GAP, max(0.12, 35 / max(len(targets), 1)))   # katak ko'p bo'lsa avtomatik tezlashadi
    aim_s, aim_e = min(0.55, gap * 0.9), min(0.15, gap * 0.3)
    for c, r in targets:
        tx, ty = cell_xy(c, r)
        a = -0.2
        for _ in range(4):                        # stvol burchagi va yoy bir-biriga moslanadi
            mx, my = px0 + BARREL_L * math.cos(a), cy0 + BARREL_L * math.sin(a)
            a = math.atan(((ty - my) - 4 * ARC_H) / (tx - mx))
        flight = max(1.2, (tx - mx) / STEP * SEC_PER_COL)
        pts = []
        K = 24
        for i in range(K + 1):
            u = i / K
            pts.append((mx + (tx - mx) * u, my + (ty - my) * u - 4 * ARC_H * u * (1 - u)))
        shots.append(dict(fire=t, hit=t + flight, c=c, r=r, a=a, pts=pts, flight=flight))
        t += gap
    dur = max(s["hit"] for s in shots) + END_PAUSE if shots else 3
    hit_at = {(s["c"], s["r"]): s["hit"] for s in shots}

    width = PAD_X + COLS * STEP - GAP + 24
    height = PAD_TOP + ROWS * STEP + 20
    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" shape-rendering="crispEdges">',
        f'<rect width="100%" height="100%" fill="{BG}"/>',
        f'<text x="24" y="24" fill="#c9d1d9" font-family="Segoe UI,Arial,sans-serif" '
        f'font-size="14" font-weight="600" shape-rendering="auto">{TITLE}</text>',
    ]

    # --- kataklar ---
    for c in range(COLS):
        for r in range(ROWS):
            x, y = PAD_X + c * STEP, PAD_TOP + r * STEP
            lvl = grid[c][r]
            if not lvl:
                o.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{EMPTY}"/>')
                continue
            col = LEVEL_COLOR[lvl]
            h = hit_at[(c, r)]
            o.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{col}">'
                f'<animate attributeName="fill" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                f'keyTimes="0;{fr(h, dur)};{fr(h + 0.07, dur)};{fr(h + 0.16, dur)}" '
                f'values="{col};#ffffff;#ffb347;{EMPTY}"/></rect>'
            )

    # --- portlashlar ---
    for s in shots:
        h = s["hit"]
        cx, cy = cell_xy(s["c"], s["r"])
        o.append(f'<g transform="translate({cx:.1f} {cy:.1f})" opacity="0">')
        o.append(
            f'<animate attributeName="opacity" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="0;{fr(h, dur)};{fr(h + 0.28, dur)}" values="0;1;0"/>'
        )
        for (dx, dy, sz, colr) in [(0, 0, 10, "#ffd23f"), (-9, -7, 4, "#ff7b00"), (8, -8, 4, "#ff7b00"),
                                   (-8, 8, 4, "#ff4d00"), (9, 7, 4, "#ffd23f")]:
            o.append(
                f'<rect x="{dx - sz / 2:.1f}" y="{dy - sz / 2:.1f}" width="{sz}" height="{sz}" fill="{colr}">'
                f'<animateTransform attributeName="transform" type="scale" dur="{dur:.2f}s" repeatCount="indefinite" '
                f'calcMode="linear" keyTimes="0;{fr(h, dur)};{fr(h + 0.28, dur)};1" values="0;0.5;1.7;1.7"/></rect>'
            )
        o.append("</g>")

    # --- yadrolar (yoy bo'ylab) ---
    for s in shots:
        f, h, pts = s["fire"], s["hit"], s["pts"]
        keys = ["0", fr(f, dur)]
        vals = [f"{pts[0][0]:.1f} {pts[0][1]:.1f}"] * 2
        for i, (x, y) in enumerate(pts):
            keys.append(fr(f + (h - f) * i / (len(pts) - 1), dur))
            vals.append(f"{x:.1f} {y:.1f}")
        keys.append("1")
        vals.append(vals[-1])
        o.append(f'<g shape-rendering="auto" opacity="0" transform="translate({vals[0]})">')
        o.append(
            f'<animateTransform attributeName="transform" type="translate" dur="{dur:.2f}s" repeatCount="indefinite" '
            f'calcMode="linear" keyTimes="{";".join(keys)}" values="{";".join(vals)}"/>'
        )
        o.append(
            f'<animate attributeName="opacity" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="0;{fr(f, dur)};{fr(h, dur)}" values="0;1;0"/>'
        )
        o.append('<circle r="5.5" fill="#374151" stroke="#fbbf24" stroke-width="2"/>')
        o.append('<circle cx="-1.4" cy="-1.4" r="1.3" fill="#9ca3af"/>')
        o.append("</g>")

    # --- zambarak ---
    o.append(f'<g shape-rendering="auto" transform="translate({px0} {cy0:.1f})">')
    # g'ildirak va g'o'la (qimirlamaydi)
    o.append('<path d="M-17 4 L12 4 L16 14 L-21 14 Z" fill="#7c4a1e" stroke="#3f2a14" stroke-width="1.5"/>')
    o.append('<circle cx="-3" cy="12" r="10" fill="#9a6a34" stroke="#3f2a14" stroke-width="2"/>')
    o.append('<g stroke="#3f2a14" stroke-width="1.6">'
             '<line x1="-3" y1="3" x2="-3" y2="21"/><line x1="-12" y1="12" x2="6" y2="12"/>'
             '<line x1="-9.4" y1="5.6" x2="3.4" y2="18.4"/><line x1="3.4" y1="5.6" x2="-9.4" y2="18.4"/></g>')
    o.append('<circle cx="-3" cy="12" r="2.6" fill="#d1d5db" stroke="#3f2a14" stroke-width="1"/>')

    # orqaga tepish (recoil)
    rk, rv = ["0"], ["0 0"]
    for s in shots:
        f = s["fire"]
        rk += [fr(f, dur), fr(f + min(0.06, gap * 0.2), dur), fr(f + min(0.4, gap * 0.8), dur)]
        rv += ["0 0", "-4 0", "0 0"]
    rk.append("1"); rv.append("0 0")
    o.append(
        f'<g><animateTransform attributeName="transform" type="translate" dur="{dur:.2f}s" repeatCount="indefinite" '
        f'calcMode="linear" keyTimes="{";".join(rk)}" values="{";".join(rv)}"/>'
    )
    # stvol burchagi
    a0 = math.degrees(shots[0]["a"]) if shots else -15
    ak, av = ["0"], [f"{a0:.2f} 0 0"]
    prev = a0
    for s in shots:
        ang = math.degrees(s["a"])
        ak += [fr(s["fire"] - aim_s, dur), fr(s["fire"] - aim_e, dur)]
        av += [f"{prev:.2f} 0 0", f"{ang:.2f} 0 0"]
        prev = ang
    ak.append("1"); av.append(f"{prev:.2f} 0 0")
    o.append(
        f'<g transform="rotate({a0:.2f} 0 0)"><animateTransform attributeName="transform" type="rotate" '
        f'dur="{dur:.2f}s" repeatCount="indefinite" calcMode="linear" keyTimes="{";".join(ak)}" values="{";".join(av)}"/>'
    )
    o.append('<circle cx="-13" cy="0" r="5" fill="#374151"/>')
    o.append('<rect x="-12" y="-6.5" width="34" height="13" rx="3" fill="#4b5563"/>')
    o.append('<rect x="-10" y="-5.5" width="30" height="3" rx="1.5" fill="#6b7280"/>')
    o.append('<rect x="-2" y="-7" width="3.5" height="14" rx="1" fill="#9ca3af"/>')
    o.append('<rect x="10" y="-7" width="3.5" height="14" rx="1" fill="#9ca3af"/>')
    o.append('<rect x="20" y="-8.5" width="6" height="17" rx="2" fill="#374151"/>')
    # chaqnash
    fk, fv = ["0"], ["0"]
    for s in shots:
        fk += [fr(s["fire"], dur), fr(s["fire"] + min(0.09, gap * 0.5), dur)]
        fv += ["1", "0"]
    o.append(
        '<g transform="translate(30 0)" opacity="0">'
        f'<animate attributeName="opacity" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="discrete" '
        f'keyTimes="{";".join(fk)}" values="{";".join(fv)}"/>'
        '<path d="M0 0 L6 -9 L8 -2 L18 -5 L11 1 L19 5 L8 4 L5 11 Z" fill="#ff9f1c"/>'
        '<path d="M0 0 L5 -5 L10 0 L5 5 Z" fill="#ffe066"/></g>'
    )
    # tutun
    for s in shots:
        f = s["fire"]
        o.append(
            '<g transform="translate(32 -2)"><circle r="5" fill="#cbd5e1" opacity="0">'
            f'<animate attributeName="opacity" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="0;{fr(f, dur)};{fr(f + 0.05, dur)};{fr(f + 0.8, dur)};1" values="0;0;0.75;0;0"/>'
            f'<animateTransform attributeName="transform" type="scale" dur="{dur:.2f}s" repeatCount="indefinite" '
            f'calcMode="linear" keyTimes="0;{fr(f, dur)};{fr(f + 0.8, dur)};1" values="0.3;0.3;2.6;2.6"/></circle></g>'
        )
    o.append("</g></g></g>")

    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    user = sys.argv[1] if len(sys.argv) > 1 else os.getenv("GITHUB_USER")
    token = os.getenv("GITHUB_TOKEN")
    live = bool(user and token)
    grid = fetch_github(user, token) if live else demo_grid()
    with open("zambarak.svg", "w", encoding="utf-8") as f:
        f.write(build(grid))
    print("zambarak.svg tayyor", "(GitHub ma'lumoti)" if live else "(demo ma'lumot)")
