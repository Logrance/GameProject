"""Generates css/scene.svg: the dusk-LA backdrop for the 800x900 board.

Run:  python3 tools/make_scene.py
Layers, back to front: sky, sun, far hills, town with lit signs, poles and
wires, foreground silhouettes, road with light streaks, drifting bokeh.
The film grain and vignette are separate CSS layers (see main.css).
"""
import math
import random
from pathlib import Path

W, H = 800, 900
HORIZON = 610
rng = random.Random(7)  # fixed seed so the scene is the same every run

TEAL_TOP, TEAL_MID, TEAL_LOW = "#16302f", "#2b5f58", "#3f7d6d"
INK, NAVY, NAVY2 = "#0b1013", "#141d2b", "#1c2a3a"
SUN, SUN_GLOW = "#ff6a3d", "#ff8a5c"
LIGHTS = ["#ff6a3d", "#ffd27a", "#7fe0c2", "#f3e9c6", "#ff4f4f", "#9fd8ff", "#c6f08a"]

out = []
add = out.append

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
add("""<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="%s"/><stop offset="0.55" stop-color="%s"/><stop offset="1" stop-color="%s"/>
  </linearGradient>
  <radialGradient id="sunGlow"><stop offset="0" stop-color="%s" stop-opacity="0.55"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>
  <radialGradient id="haze" cx="0.35" cy="0.72" r="0.5"><stop offset="0" stop-color="#ffb37a" stop-opacity="0.18"/><stop offset="1" stop-color="#ffb37a" stop-opacity="0"/></radialGradient>
  <linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a2630"/><stop offset="1" stop-color="#0c1216"/></linearGradient>
  <filter id="soft" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="1.6"/></filter>
  <filter id="glow" x="-100%%" y="-100%%" width="300%%" height="300%%"><feGaussianBlur stdDeviation="5"/></filter>
""" % (TEAL_TOP, TEAL_MID, TEAL_LOW, SUN_GLOW, SUN_GLOW))
for i, c in enumerate(LIGHTS):
    add(f'  <radialGradient id="b{i}"><stop offset="0" stop-color="{c}" stop-opacity="0.9"/>'
        f'<stop offset="0.55" stop-color="{c}" stop-opacity="0.45"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
add("</defs>")

add("""<style>
  .pulse { animation: pulse var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  .drift { animation: drift var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  .sun   { animation: sun 6s ease-in-out infinite alternate; transform-origin: 620px 250px; }
  @keyframes pulse { from { opacity: var(--a); } to { opacity: calc(var(--a) * 0.35); } }
  @keyframes drift { from { transform: translate(0, 0); } to { transform: translate(var(--x), var(--y)); } }
  @keyframes sun   { from { transform: scale(1); } to { transform: scale(1.06); } }
</style>""")

# Sky, sun, warm haze
add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
add('<g class="sun"><circle cx="620" cy="250" r="120" fill="url(#sunGlow)"/>'
    f'<circle cx="620" cy="250" r="40" fill="{SUN}" filter="url(#soft)"/></g>')
add(f'<rect width="{W}" height="{H}" fill="url(#haze)"/>')


def ridge(base, amp, step, color, seed_offset=0.0, opacity=1.0):
    """A wobbly silhouette from left to right, filled down to the bottom."""
    pts = []
    x = -20
    while x <= W + 20:
        y = base - amp * (0.5 + 0.5 * math.sin(x / 140 + seed_offset)) - rng.uniform(0, amp * 0.35)
        pts.append(f"{x:.0f},{y:.0f}")
        x += step
    add(f'<polygon points="-20,{H} {" ".join(pts)} {W + 20},{H}" fill="{color}" opacity="{opacity}"/>')


ridge(HORIZON - 30, 60, 40, NAVY2, 1.3, 0.85)   # far hills
ridge(HORIZON + 10, 35, 26, NAVY, 4.0)          # nearer hills

# Town: low blocks along the horizon, with lit windows and signs
x = 30
while x < W - 60:
    w = rng.randint(30, 80)
    h = rng.randint(18, 70)
    add(f'<rect x="{x}" y="{HORIZON + 30 - h}" width="{w}" height="{h + 40}" fill="{NAVY}"/>')
    for _ in range(rng.randint(0, 3)):
        c = rng.choice(LIGHTS)
        lw, lh = rng.randint(6, 22), rng.randint(4, 12)
        lx = x + rng.randint(2, max(3, w - lw - 2))
        ly = HORIZON + 30 - h + rng.randint(4, max(5, h - lh))
        add(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" fill="{c}" opacity="0.9" filter="url(#soft)"/>')
        add(f'<rect x="{lx - 3}" y="{ly - 3}" width="{lw + 6}" height="{lh + 6}" fill="{c}" opacity="0.35" filter="url(#glow)"/>')
    x += w + rng.randint(4, 20)

# A tall roadside sign on a pole (no real brand: a plain two-stripe diner sign)
add(f'<rect x="166" y="470" width="8" height="190" fill="{INK}"/>')
add('<g filter="url(#soft)"><rect x="146" y="418" width="48" height="62" rx="3" fill="#f3e9c6"/>'
    '<rect x="152" y="436" width="36" height="9" fill="#3f6fb5"/><rect x="152" y="450" width="36" height="9" fill="#e2483d"/></g>')
add('<rect x="146" y="418" width="48" height="62" rx="3" fill="#ffe7b0" opacity="0.35" filter="url(#glow)"/>')
add('<rect x="150" y="492" width="40" height="70" fill="#e2483d" opacity="0.9" filter="url(#soft)"/>'
    '<rect x="156" y="500" width="28" height="54" fill="#ffb27a" opacity="0.5" filter="url(#soft)"/>')

# Telegraph poles receding toward the vanishing point, joined by sagging wires
poles = [(95, 70, 9, 70), (330, 300, 5, 40), (470, 360, 4, 30), (560, 395, 3, 24), (625, 420, 2, 18)]
tops = []
for px, top, thick, arm in poles:
    add(f'<rect x="{px - thick / 2:.1f}" y="{top}" width="{thick}" height="{HORIZON + 80 - top}" fill="{INK}"/>')
    add(f'<rect x="{px - arm}" y="{top + 12}" width="{arm * 2}" height="{max(2, thick // 2)}" fill="{INK}"/>')
    add(f'<rect x="{px - arm * 0.7:.0f}" y="{top + 28}" width="{arm * 1.4:.0f}" height="{max(2, thick // 2)}" fill="{INK}"/>')
    tops.append((px, top, arm))
for (x1, y1, a1), (x2, y2, a2) in zip(tops, tops[1:]):
    for k, (o1, o2) in enumerate([(-a1, -a2), (a1, a2), (-a1 * 0.7, -a2 * 0.7)]):
        dy = 12 if k < 2 else 28
        sx, sy, ex, ey = x1 + o1, y1 + dy, x2 + o2, y2 + dy
        sag = 18 + (x2 - x1) * 0.05
        add(f'<path d="M{sx:.0f},{sy} Q{(sx + ex) / 2:.0f},{max(sy, ey) + sag:.0f} {ex:.0f},{ey}" '
            f'stroke="{INK}" stroke-width="1.6" fill="none" opacity="0.9"/>')
# wires leaving the top of the frame from the nearest pole
for o in (-70, 70):
    add(f'<path d="M{95 + o},82 Q{40 + o},40 {-10 + o},0" stroke="{INK}" stroke-width="2" fill="none"/>')

# Foreground silhouettes: two palms on the left, a dark mass on the right
def palm(base_x, base_y, top_x, top_y, size):
    add(f'<path d="M{base_x},{base_y} Q{base_x + 6},{(base_y + top_y) / 2} {top_x},{top_y}" '
        f'stroke="{INK}" stroke-width="{size * 0.11:.1f}" fill="none"/>')
    for ang in (-170, -140, -110, -75, -40, -10, 20, 160, 200):
        a = math.radians(ang)
        length = size * rng.uniform(0.8, 1.05)
        ex = top_x + length * math.cos(a)
        ey = top_y + length * 0.45 * math.sin(a) + length * 0.45   # fronds droop
        cx, cy = (top_x + ex) / 2, min(top_y, ey) - size * 0.22
        add(f'<path d="M{top_x},{top_y} Q{cx:.0f},{cy:.0f} {ex:.0f},{ey:.0f}" stroke="{INK}" '
            f'stroke-width="{size * 0.05:.1f}" stroke-linecap="round" fill="none"/>')
        for t in [i / 9 for i in range(2, 10)]:          # leaflets hanging off each frond
            qx = (1 - t) ** 2 * top_x + 2 * (1 - t) * t * cx + t * t * ex
            qy = (1 - t) ** 2 * top_y + 2 * (1 - t) * t * cy + t * t * ey
            add(f'<line x1="{qx:.0f}" y1="{qy:.0f}" x2="{qx + rng.uniform(-4, 4):.0f}" '
                f'y2="{qy + size * 0.16 * (1 - t * 0.5):.0f}" stroke="{INK}" stroke-width="{size * 0.025:.1f}"/>')


palm(28, 700, 40, 150, 95)
palm(250, 640, 238, 360, 55)
add(f'<path d="M{W},250 C735,270 700,360 690,470 C680,560 640,640 600,700 L{W},700 Z" fill="{INK}"/>')
add(f'<path d="M{W},420 C760,430 730,520 700,600 L{W},620 Z" fill="#05080a" opacity="0.8"/>')

# The road: the player stands on this strip at the bottom of the board
ROAD_TOP = 760
add(f'<path d="M-20,{ROAD_TOP + 10} C200,{ROAD_TOP - 25} 520,{ROAD_TOP - 10} {W + 20},{ROAD_TOP - 30} '
    f'L{W + 20},{H} L-20,{H} Z" fill="url(#road)"/>')
add(f'<path d="M-20,{ROAD_TOP + 2} C200,{ROAD_TOP - 33} 520,{ROAD_TOP - 18} {W + 20},{ROAD_TOP - 38}" '
    f'stroke="#7fe0c2" stroke-width="2" fill="none" opacity="0.35"/>')
# light trails: a red tail-light streak and a pale lane line
add(f'<path d="M-20,{H - 70} C260,{H - 105} 520,{H - 80} {W + 20},{H - 120}" stroke="#ff4f4f" stroke-width="5" '
    'fill="none" opacity="0.55" filter="url(#soft)"/>')
add(f'<path d="M-20,{H - 24} C300,{H - 50} 560,{H - 30} {W + 20},{H - 62}" stroke="#c6f08a" stroke-width="3" '
    'stroke-dasharray="28 22" fill="none" opacity="0.28"/>')

# Bokeh: soft out-of-focus lights that drift and pulse, clustered around the town
def bokeh(count, y_lo, y_hi, radii, alpha):
    for _ in range(count):
        i = rng.randrange(len(LIGHTS))
        r = rng.choice(radii)
        cx, cy = rng.uniform(-10, W + 10), rng.uniform(y_lo, y_hi)
        a = round(rng.uniform(*alpha), 2)
        drift = (f"--d:{rng.uniform(5, 11):.1f}s;--o:-{rng.uniform(0, 9):.1f}s;"
                 f"--x:{rng.uniform(-16, 16):.0f}px;--y:{rng.uniform(-12, 6):.0f}px")
        pulse = f"--a:{a};--d:{rng.uniform(2, 6):.1f}s;--o:-{rng.uniform(0, 6):.1f}s"
        add(f'<g class="drift" style="{drift}"><circle class="pulse" style="{pulse}" '
            f'cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="url(#b{i})" opacity="{a}"/></g>')


bokeh(40, HORIZON - 40, HORIZON + 70, [5, 7, 9, 12, 16], (0.55, 0.95))   # town lights
bokeh(14, HORIZON + 80, H - 30, [18, 24, 32, 40], (0.18, 0.4))           # big, close, out of focus
bokeh(10, 120, HORIZON - 60, [6, 10, 16], (0.15, 0.35))                  # a few in the sky haze

add("</svg>")
Path(__file__).resolve().parent.parent.joinpath("css", "scene.svg").write_text("\n".join(out))
print("wrote css/scene.svg")
