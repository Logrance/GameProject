"""Generates css/scene.svg: an abstract night backdrop for the 800x900 board.

Run:  python3 tools/make_scene.py
A starry sky fading into a soft teal city glow, a hazy suggestion of a skyline
made of overlapping translucent blocks, out-of-focus city lights, and a plain
dark floor for the player to stand on. Film grain and vignette are CSS layers.
"""
import random
from pathlib import Path

W, H = 800, 900
HORIZON = 700        # where the city glow peaks
FLOOR = 770          # top of the plain floor strip the player stands on
rng = random.Random(11)  # fixed seed so the scene is the same every run

LIGHTS = ["#ffd27a", "#7fe0c2", "#f3e9c6", "#ff8a5c", "#9fd8ff", "#c6f08a", "#ff6a7a"]

out = []
add = out.append

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
add("""<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0"    stop-color="#05080f"/>
    <stop offset="0.45" stop-color="#0a1620"/>
    <stop offset="0.72" stop-color="#12303a"/>
    <stop offset="0.80" stop-color="#1d4a4a"/>
    <stop offset="0.86" stop-color="#0d1a20"/>
    <stop offset="1"    stop-color="#070b0e"/>
  </linearGradient>
  <radialGradient id="cityGlow" cx="0.5" cy="0.79" r="0.6" gradientTransform="translate(0.5 0.79) scale(1.4 0.35) translate(-0.5 -0.79)">
    <stop offset="0" stop-color="#ffb37a" stop-opacity="0.22"/>
    <stop offset="0.5" stop-color="#7fe0c2" stop-opacity="0.10"/>
    <stop offset="1" stop-color="#7fe0c2" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0b1418"/><stop offset="1" stop-color="#05080a"/>
  </linearGradient>
  <filter id="haze" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="starGlow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.2"/></filter>
""")
for i, c in enumerate(LIGHTS):
    add(f'  <radialGradient id="b{i}"><stop offset="0" stop-color="{c}" stop-opacity="0.95"/>'
        f'<stop offset="0.5" stop-color="{c}" stop-opacity="0.4"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
add("</defs>")

add("""<style>
  .tw    { animation: tw var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  .pulse { animation: pulse var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  .drift { animation: drift var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  @keyframes tw    { from { opacity: var(--a); } to { opacity: 0.08; } }
  @keyframes pulse { from { opacity: var(--a); } to { opacity: calc(var(--a) * 0.4); } }
  @keyframes drift { from { transform: translate(0, 0); } to { transform: translate(var(--x), var(--y)); } }
</style>""")

# Sky and the warm-teal glow a city throws up into the night
add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
add(f'<rect width="{W}" height="{H}" fill="url(#cityGlow)"/>')

# Stars: dense and bright high up, thinning out as they near the city glow
for _ in range(260):
    y = (rng.random() ** 1.7) * (HORIZON - 120)
    x = rng.uniform(0, W)
    r = rng.choice([0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.4])
    a = round(rng.uniform(0.35, 0.95) * (1 - y / HORIZON * 0.6), 2)
    color = rng.choice(["#ffffff", "#ffffff", "#f3e9c6", "#cfe9ff"])
    if rng.random() < 0.35:   # some twinkle
        style = f"--a:{a};--d:{rng.uniform(1.5, 4.5):.1f}s;--o:-{rng.uniform(0, 4):.1f}s"
        add(f'<circle class="tw" style="{style}" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{color}" opacity="{a}"/>')
    else:
        add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{color}" opacity="{a}"/>')

# A handful of brighter stars with a soft halo
for _ in range(9):
    x, y = rng.uniform(30, W - 30), rng.uniform(30, HORIZON - 260)
    style = f"--a:0.9;--d:{rng.uniform(2.5, 5):.1f}s;--o:-{rng.uniform(0, 5):.1f}s"
    add(f'<g class="tw" style="{style}"><circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#f3e9c6" opacity="0.5" filter="url(#starGlow)"/>'
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="1.6" fill="#ffffff"/></g>')

# The skyline, only suggested: soft translucent blocks in three depth layers
for depth, (color, alpha, hmin, hmax, wmin, wmax) in enumerate([
        ("#1d3c44", 0.35, 60, 190, 40, 110),   # far: pale and tall
        ("#142a33", 0.55, 40, 130, 30, 90),    # middle
        ("#0c1a21", 0.85, 20, 80, 25, 70)]):   # near: dark and low
    x = rng.uniform(-40, 0)
    while x < W:
        w, h = rng.uniform(wmin, wmax), rng.uniform(hmin, hmax)
        add(f'<rect x="{x:.0f}" y="{FLOOR - h:.0f}" width="{w:.0f}" height="{h + 5:.0f}" fill="{color}" '
            f'opacity="{alpha}" filter="url(#haze)"/>')
        x += w * rng.uniform(0.55, 1.1)

# Out-of-focus city lights clustered along the skyline, plus a few close-up blurs
def bokeh(count, y_lo, y_hi, radii, alpha):
    for _ in range(count):
        i = rng.randrange(len(LIGHTS))
        r = rng.choice(radii)
        cx, cy = rng.uniform(-10, W + 10), rng.uniform(y_lo, y_hi)
        a = round(rng.uniform(*alpha), 2)
        drift = (f"--d:{rng.uniform(6, 12):.1f}s;--o:-{rng.uniform(0, 9):.1f}s;"
                 f"--x:{rng.uniform(-12, 12):.0f}px;--y:{rng.uniform(-8, 4):.0f}px")
        pulse = f"--a:{a};--d:{rng.uniform(2, 6):.1f}s;--o:-{rng.uniform(0, 6):.1f}s"
        add(f'<g class="drift" style="{drift}"><circle class="pulse" style="{pulse}" '
            f'cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="url(#b{i})" opacity="{a}"/></g>')


bokeh(55, FLOOR - 150, FLOOR - 10, [3, 4, 5, 7, 9, 12], (0.45, 0.9))
bokeh(10, FLOOR - 260, FLOOR - 120, [14, 20, 28], (0.12, 0.25))

# A plain dark floor for the player to stand on
add(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="url(#floor)"/>')

add("</svg>")
Path(__file__).resolve().parent.parent.joinpath("css", "scene.svg").write_text("\n".join(out))
print("wrote css/scene.svg")
