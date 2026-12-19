"""Generates css/scene.svg: an abstract LA-at-dusk backdrop for the 800x900 board.

Run:  python3 tools/make_scene.py
Flat, simplified shapes: a dusk sky (blue to teal to dusty rose to peach), the
first few stars, hazy layered mountain ridges, a low sprawl with a small cluster
of downtown towers catching the last light, a few windows lighting up, and a
plain dark floor for the player. Film grain and vignette are CSS layers.
"""
import math
import random
from pathlib import Path

W, H = 800, 900
FLOOR = 770          # top of the plain floor strip the player stands on
rng = random.Random(23)  # fixed seed so the scene is the same every run

WINDOW_LIGHTS = ["#ffd27a", "#ffe9b8", "#ffb37a", "#f3e9c6", "#9fe3d0"]

out = []
add = out.append

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
add("""<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0"    stop-color="#14213a"/>
    <stop offset="0.25" stop-color="#253f5c"/>
    <stop offset="0.40" stop-color="#3f6672"/>
    <stop offset="0.49" stop-color="#9a8a90"/>
    <stop offset="0.55" stop-color="#e0a087"/>
    <stop offset="0.61" stop-color="#f6b37e"/>
    <stop offset="1"    stop-color="#f3ad7c"/>
  </linearGradient>
  <linearGradient id="hazeUp" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="#f6c39a" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#f6c39a" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1a1d30"/><stop offset="1" stop-color="#0c0e18"/>
  </linearGradient>
  <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="0.8"/></filter>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.5"/></filter>
</defs>""")

add("""<style>
  .tw { animation: tw var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  .on { animation: on var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  @keyframes tw { from { opacity: var(--a); } to { opacity: 0.1; } }
  @keyframes on { from { opacity: var(--a); } to { opacity: calc(var(--a) * 0.55); } }
</style>""")

add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

# The first stars of the evening: only a few, and only high up where it's darkest
for _ in range(45):
    x, y = rng.uniform(0, W), (rng.random() ** 1.5) * 300
    r = rng.choice([0.6, 0.8, 1.0, 1.2])
    a = round(rng.uniform(0.3, 0.85) * (1 - y / 380), 2)
    style = f"--a:{a};--d:{rng.uniform(2, 5):.1f}s;--o:-{rng.uniform(0, 5):.1f}s"
    add(f'<circle class="tw" style="{style}" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff6e0" opacity="{a}"/>')
add('<g class="tw" style="--a:0.95;--d:4s;--o:-1s"><circle cx="612" cy="118" r="5" fill="#fff1d6" opacity="0.45" filter="url(#glow)"/>'
    '<circle cx="612" cy="118" r="1.8" fill="#ffffff"/></g>')   # the evening star


def ridge(base, peaks, color, opacity=1.0):
    """A mountain ridge: straight-edged, flat-coloured, like a cut-paper layer."""
    pts = [(-20, base)]
    for px, py in peaks:
        pts.append((px, py))
    pts.append((W + 20, base))
    poly = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    add(f'<polygon points="-20,{H} {poly} {W + 20},{H}" fill="{color}" opacity="{opacity}"/>')


def jagged(x0, x1, base, height, n, jitter):
    """Peaks for a ridge: a broad hump with irregular shoulders."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        bump = jitter * (1.8 if i % 2 else -0.6)            # alternate peaks and saddles
        y = base - height * math.sin(math.pi * t) ** 0.6 - bump - rng.uniform(-jitter, jitter) * 0.6
        pts.append((x, y))
    return pts


# Mountains, far to near: each layer darker and less hazy (atmospheric perspective)
ridge(640, jagged(-40, 520, 640, 125, 16, 12) + jagged(430, 860, 640, 155, 14, 13), "#8a7f98")
add(f'<rect x="0" y="520" width="{W}" height="140" fill="url(#hazeUp)"/>')
ridge(660, jagged(-60, 380, 660, 85, 12, 8) + jagged(300, 860, 660, 105, 16, 9), "#5d5d7e")
add(f'<rect x="0" y="590" width="{W}" height="80" fill="url(#hazeUp)" opacity="0.6"/>')
ridge(690, jagged(-40, 300, 690, 45, 10, 5) + jagged(260, 860, 690, 38, 14, 5), "#41435f")


def building(x, w, h, color, lit_chance, rim=None):
    """A flat block with an optional sunlit edge and a few windows switching on."""
    y = FLOOR - h
    add(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h + 2:.0f}" fill="{color}"/>')
    if rim:
        add(f'<rect x="{x:.0f}" y="{y:.0f}" width="{max(2, w * 0.18):.0f}" height="{h + 2:.0f}" fill="{rim}" opacity="0.55"/>')
    rows, cols = int(h // 11), int(w // 9)
    for r in range(1, rows):
        for c in range(cols):
            if rng.random() < lit_chance:
                color_w = rng.choice(WINDOW_LIGHTS)
                a = round(rng.uniform(0.55, 0.95), 2)
                style = f"--a:{a};--d:{rng.uniform(3, 9):.1f}s;--o:-{rng.uniform(0, 9):.1f}s"
                add(f'<rect class="on" style="{style}" x="{x + 3 + c * 9:.0f}" y="{y + r * 11:.0f}" '
                    f'width="4" height="5" fill="{color_w}" opacity="{a}" filter="url(#soft)"/>')


# Downtown: a small cluster of towers off-centre, catching the last light on one side
towers = [(318, 34, 180), (356, 46, 235), (408, 30, 150), (444, 40, 205), (290, 26, 120), (490, 28, 110)]
for x, w, h in towers:
    building(x, w, h, "#2c2f4c", 0.18, rim="#c98f86")
# the tallest tower gets a crown, as LA's skyline does
add('<polygon points="356,535 402,535 393,518 365,518" fill="#2c2f4c"/>')
add('<rect x="377" y="498" width="3" height="20" fill="#2c2f4c"/>')
add('<circle cx="378.5" cy="497" r="2.5" fill="#ff6a5a" opacity="0.9" class="tw" style="--a:0.9;--d:1.2s;--o:0s"/>')

# The sprawl: long, low blocks stretching across the whole width
x = -10
while x < W:
    w, h = rng.uniform(30, 90), rng.uniform(14, 48)
    if not (280 < x < 520 and h > 30):  # keep the downtown cluster readable
        building(x, w, h, "#232540", 0.10)
    x += w + rng.uniform(-6, 4)
x = -20
while x < W:
    w, h = rng.uniform(40, 110), rng.uniform(8, 26)
    building(x, w, h, "#1b1d33", 0.07)
    x += w + rng.uniform(-8, 2)

# A plain dark floor for the player to stand on
add(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="url(#floor)"/>')

add("</svg>")
Path(__file__).resolve().parent.parent.joinpath("css", "scene.svg").write_text("\n".join(out))
print("wrote css/scene.svg")
