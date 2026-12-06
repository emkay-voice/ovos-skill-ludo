# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The Ludo board as Emkay keeps it: the cross with its four yards, the
stars and globes, every piece with its number, the players' names by their
colours, whose turn it is and Emkay's last throw. One plain SVG - 800 x 500
lying, 480 x 960 standing - no scripts, no filters."""
import math
from xml.sax.saxutils import escape

from .engine import GOAL, LANE, playing, square

HEX = {"green": "#1f9d55", "yellow": "#f0b81f", "blue": "#2d74da", "red": "#dd3b30"}
TINT = {"green": "#c9ecd6", "yellow": "#fbecc0", "blue": "#cfe0f8", "red": "#f7d0cd"}
BG = "#10141f"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"

PATH = ([(c, 6) for c in range(1, 6)] + [(6, r) for r in range(5, -1, -1)] + [(7, 0)]
        + [(8, r) for r in range(0, 6)] + [(c, 6) for c in range(9, 15)] + [(14, 7)]
        + [(c, 8) for c in range(14, 8, -1)] + [(8, r) for r in range(9, 15)] + [(7, 14)]
        + [(6, r) for r in range(14, 8, -1)] + [(c, 8) for c in range(5, -1, -1)] + [(0, 7), (0, 6)])
LANES = [[(c, 7) for c in range(1, 6)], [(7, r) for r in range(1, 6)],
         [(c, 7) for c in range(13, 8, -1)], [(7, r) for r in range(13, 8, -1)]]
YARDS = [(0, 0), (9, 0), (9, 9), (0, 9)]
assert len(PATH) == 52


def _star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def _globe(cx, cy, r):
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#3b4a6b" stroke-width="{r * 0.18:.1f}"/>'
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r * 0.45:.1f}" ry="{r:.1f}" fill="none" stroke="#3b4a6b" '
            f'stroke-width="{r * 0.14:.1f}"/><line x1="{cx - r:.1f}" y1="{cy:.1f}" x2="{cx + r:.1f}" y2="{cy:.1f}" '
            f'stroke="#3b4a6b" stroke-width="{r * 0.14:.1f}"/>')


def _piece(cx, cy, r, colour, number):
    return (f'<circle cx="{cx:.1f}" cy="{cy + r * 0.15:.1f}" r="{r:.1f}" fill="#000" fill-opacity="0.3"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{HEX[colour]}" stroke="#ffffff" stroke-width="{r * 0.16:.1f}"/>'
            f'<text x="{cx:.1f}" y="{cy + r * 0.38:.1f}" text-anchor="middle" font-size="{r * 1.1:.0f}" font-weight="bold" '
            f'fill="#ffffff" {FONT}>{number}</text>')


def where(g, colour, r):
    """The cell (col, row) of a piece at r, or None at home / in the goal."""
    seat = g["order"].index(colour)
    if r < 0 or r == GOAL:
        return None
    if r >= LANE:
        return LANES[seat][r - LANE]
    return PATH[square(g, colour, r)]


def board(g, x0, y0, size):
    cell = size / 15
    cx = lambda c: x0 + (c + 0.5) * cell
    cy = lambda r: y0 + (r + 0.5) * cell
    out = [f'<rect x="{x0 - 4}" y="{y0 - 4}" width="{size + 8}" height="{size + 8}" rx="10" fill="#f7f4ec"/>']
    order = g["order"]
    for seat, (yc, yr) in enumerate(YARDS):
        colour = order[seat]
        out.append(f'<rect x="{x0 + yc * cell:.1f}" y="{y0 + yr * cell:.1f}" width="{6 * cell:.1f}" height="{6 * cell:.1f}" '
                   f'fill="{HEX[colour]}"/>')
        out.append(f'<rect x="{x0 + (yc + 0.9) * cell:.1f}" y="{y0 + (yr + 0.9) * cell:.1f}" width="{4.2 * cell:.1f}" '
                   f'height="{4.2 * cell:.1f}" rx="{cell * 0.6:.1f}" fill="#ffffff"/>')
        for i, (dc, dr) in enumerate(((2, 2), (4, 2), (2, 4), (4, 4))):
            out.append(f'<circle cx="{cx(yc + dc - 0.5):.1f}" cy="{cy(yr + dr - 0.5):.1f}" r="{cell * 0.62:.1f}" '
                       f'fill="{TINT[colour]}" stroke="{HEX[colour]}" stroke-width="2"/>')
    for idx, (c, r) in enumerate(PATH):
        seat = idx // 13 if idx % 13 == 0 else None
        fill = HEX[order[seat]] if seat is not None else "#ffffff"
        out.append(f'<rect x="{x0 + c * cell:.1f}" y="{y0 + r * cell:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                   f'fill="{fill}" stroke="#8d93a3" stroke-width="1"/>')
        if idx % 13 in (4, 11):
            out.append(_star(cx(c), cy(r), cell * 0.38, "#7a5af5"))
        elif idx % 13 == 8:
            out.append(_globe(cx(c), cy(r), cell * 0.32))
        elif idx % 13 == 0:
            out.append(_globe(cx(c), cy(r), cell * 0.32).replace("#3b4a6b", "#ffffff"))
    for seat, lane in enumerate(LANES):
        for c, r in lane:
            out.append(f'<rect x="{x0 + c * cell:.1f}" y="{y0 + r * cell:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                       f'fill="{HEX[order[seat]]}" stroke="#8d93a3" stroke-width="1"/>')
    mid = (x0 + 7.5 * cell, y0 + 7.5 * cell)
    for seat in range(4):
        # the triangle of each seat points from its own side into the middle
        tri = {0: [(6, 6), (6, 9)], 1: [(6, 6), (9, 6)], 2: [(9, 6), (9, 9)], 3: [(6, 9), (9, 9)]}[seat]
        pts = " ".join(f"{x0 + p[0] * cell:.1f},{y0 + p[1] * cell:.1f}" for p in tri)
        out.append(f'<polygon points="{pts} {mid[0]:.1f},{mid[1]:.1f}" fill="{HEX[order[seat]]}" stroke="#ffffff" stroke-width="2"/>')
    # the pieces: at home in the yard, on the board (side by side when more share a cell), in the goal
    cells = {}
    for colour in playing(g) or order:
        for i, r in enumerate(g["pieces"].get(colour, [-1] * 4)):
            seat = order.index(colour)
            if r < 0:
                yc, yr = YARDS[seat]
                dc, dr = ((2, 2), (4, 2), (2, 4), (4, 4))[i]
                out.append(_piece(cx(yc + dc - 0.5), cy(yr + dr - 0.5), cell * 0.5, colour, i + 1))
            elif r == GOAL:
                tri_mid = {0: (6.6, 7.5), 1: (7.5, 6.6), 2: (8.4, 7.5), 3: (7.5, 8.4)}[seat]
                off = (i - 1.5) * cell * 0.34
                px = x0 + tri_mid[0] * cell + (0 if seat in (0, 2) else off)
                py = y0 + tri_mid[1] * cell + (off if seat in (0, 2) else 0)
                out.append(_piece(px, py, cell * 0.22, colour, i + 1))
            else:
                cells.setdefault(where(g, colour, r), []).append((colour, i))
    last = g.get("last")
    for (c, r), here in cells.items():
        n = len(here)
        for k, (colour, i) in enumerate(here):
            dx = (k - (n - 1) / 2) * cell * 0.32
            out.append(_piece(cx(c) + dx, cy(r) - (k % 2) * cell * 0.1, cell * (0.42 if n == 1 else 0.3), colour, i + 1))
    if last and last.get("to", -1) >= 0 and last["to"] != GOAL:
        c, r = where(g, last["colour"], last["to"])
        out.append(f'<rect x="{x0 + c * cell - 2:.1f}" y="{y0 + r * cell - 2:.1f}" width="{cell + 4:.1f}" height="{cell + 4:.1f}" '
                   f'fill="none" stroke="{GOLD}" stroke-width="3.5" rx="4"/>')
    return "".join(out)


def _die(x, y, s, value):
    spots = {1: [(1, 1)], 2: [(0, 0), (2, 2)], 3: [(0, 0), (1, 1), (2, 2)], 4: [(0, 0), (2, 0), (0, 2), (2, 2)],
             5: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)], 6: [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2)]}[value]
    out = [f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * 0.18:.1f}" fill="#ffffff"/>']
    for a, b in spots:
        out.append(f'<circle cx="{x + s * (0.25 + a * 0.25):.1f}" cy="{y + s * (0.25 + b * 0.25):.1f}" r="{s * 0.09:.1f}" fill="#10141f"/>')
    return "".join(out)


def panel(g, words, x, y, w):
    p = words.get("panel", {})
    out = []
    row = y
    for colour in playing(g):
        name = g["players"][colour]
        name = words["say"]["emkay"] if name == "emkay" else name
        home = sum(1 for r in g["pieces"][colour] if r < 0)
        goal = sum(1 for r in g["pieces"][colour] if r == GOAL)
        turn = g.get("turn") == colour and not g.get("over")
        if turn:
            out.append(f'<rect x="{x - 8}" y="{row - 30}" width="{w + 16}" height="54" rx="12" fill="#222a3d" stroke="{GOLD}" stroke-width="2"/>')
        out.append(f'<circle cx="{x + 14}" cy="{row - 4}" r="14" fill="{HEX[colour]}" stroke="#fff" stroke-width="2.5"/>')
        out.append(f'<text x="{x + 38}" y="{row + 4}" font-size="22" font-weight="bold" fill="#eef2ff" {FONT}>{escape(name)}</text>')
        out.append(f'<text x="{x + w}" y="{row + 4}" text-anchor="end" font-size="15" fill="#aab3c8" {FONT}>'
                   f'{escape(p.get("home", "home"))} {home} · {escape(p.get("goal", "goal"))} {goal}</text>')
        row += 66
    if g.get("over"):
        winner = g["players"].get(g["winner"])
        winner = words["say"]["emkay"] if winner == "emkay" else winner
        out.append(f'<text x="{x + w / 2}" y="{row + 20}" text-anchor="middle" font-size="26" font-weight="bold" '
                   f'fill="{GOLD}" {FONT}>{escape(p.get("won", ""))} {escape(winner or "")}</text>')
    elif g.get("rolled"):
        out.append(f'<text x="{x}" y="{row + 18}" font-size="16" fill="#aab3c8" {FONT}>{escape(p.get("emkay_throws", ""))}</text>')
        for k, v in enumerate(g["rolled"][-4:]):
            out.append(_die(x + k * 46, row + 30, 38, v))
    return "".join(out)


def compose(g, words, title="LUDO", portrait=False):
    head = (f'<text x="{{x}}" y="{{y}}" text-anchor="{{a}}" font-size="34" font-weight="bold" letter-spacing="4" '
            f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
    if portrait:
        W, H = 480, 960
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=W / 2, y=58, a="middle"),
                 board(g, 22, 96, W - 44), panel(g, words, 40, 600, W - 80), "</svg>"]
    else:
        W, H = 800, 500
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', board(g, 18, 18, 464),
                 head.format(x=520, y=60, a="start"), panel(g, words, 524, 130, 252), "</svg>"]
    return "".join(parts)
