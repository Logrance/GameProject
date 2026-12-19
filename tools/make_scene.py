"""Generates css/scene.svg: an abstract blue-hour backdrop for the 800x900 board.

Run:  python3 tools/make_scene.py
Mood: a modernist glass pavilion glowing at dusk on the edge of a wide, empty
forecourt. Flat shapes only: a deep blue sky, a low far horizon, a luminous
pavilion under a thin floating roof held up by branching columns, a line of
lamps receding into the distance, and a dark open ground for the player.
Film grain and vignette are separate CSS layers.
"""
import random
from pathlib import Path

W, H = 800, 900
HORIZON = 640
FLOOR = 790          # where the player's feet are (bottom 110px is ground)
rng = random.Random(5)

out = []
add = out.append

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
add("""<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0"    stop-color="#0a1230"/>
    <stop offset="0.35" stop-color="#16246a"/>
    <stop offset="0.62" stop-color="#2a3c8c"/>
    <stop offset="0.71" stop-color="#3d55a2"/>
  </linearGradient>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#121a3a"/>
    <stop offset="0.35" stop-color="#0b1128"/>
    <stop offset="1" stop-color="#05081a"/>
  </linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff"/>
    <stop offset="0.6" stop-color="#dff1ff"/>
    <stop offset="1" stop-color="#a9cdf2"/>
  </linearGradient>
  <linearGradient id="spill" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#cfe6ff" stop-opacity="0.45"/>
    <stop offset="1" stop-color="#cfe6ff" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="halo"><stop offset="0" stop-color="#fff3d6" stop-opacity="0.9"/>
    <stop offset="0.35" stop-color="#ffe2a8" stop-opacity="0.35"/><stop offset="1" stop-color="#ffe2a8" stop-opacity="0"/></radialGradient>
  <radialGradient id="pavGlow" cx="0.5" cy="0.6" r="0.6"><stop offset="0" stop-color="#bfe0ff" stop-opacity="0.5"/>
    <stop offset="1" stop-color="#bfe0ff" stop-opacity="0"/></radialGradient>
  <radialGradient id="tail"><stop offset="0" stop-color="#ff5a4a" stop-opacity="1"/>
    <stop offset="1" stop-color="#ff5a4a" stop-opacity="0"/></radialGradient>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.2"/></filter>
  <filter id="blurBig" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter>
</defs>""")

add("""<style>
  .lamp { animation: lamp var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  .tw   { animation: tw var(--d) ease-in-out infinite alternate; animation-delay: var(--o); }
  @keyframes lamp { from { opacity: 1; } to { opacity: 0.75; } }
  @keyframes tw   { from { opacity: var(--a); } to { opacity: 0.1; } }
</style>""")

# Sky, a few early stars high up
add(f'<rect width="{W}" height="{HORIZON + 5}" fill="url(#sky)"/>')
for _ in range(30):
    x, y = rng.uniform(0, W), (rng.random() ** 1.6) * 260
    a = round(rng.uniform(0.25, 0.7), 2)
    style = f"--a:{a};--d:{rng.uniform(2, 5):.1f}s;--o:-{rng.uniform(0, 5):.1f}s"
    add(f'<circle class="tw" style="{style}" cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice([0.7, 0.9, 1.1])}" fill="#e8eeff" opacity="{a}"/>')

# A low, dark far horizon: a long thin band, barely higher than the ground
add(f'<polygon points="0,{HORIZON - 6} 260,{HORIZON - 9} 520,{HORIZON - 5} {W},{HORIZON - 8} {W},{HORIZON + 4} 0,{HORIZON + 4}" fill="#1a2350"/>')

# The ground: one wide, dark, empty forecourt
add(f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#ground)"/>')
# a faint pale kerb line sweeping in from the left, the only mark on the ground
add(f'<path d="M0,{HORIZON + 95} L{W},{HORIZON + 22}" stroke="#7f95d6" stroke-width="2" opacity="0.25"/>')

# The pavilion: a glowing glass volume under a thin, floating, tilted roof
add(f'<ellipse cx="170" cy="{HORIZON - 70}" rx="260" ry="130" fill="url(#pavGlow)"/>')
glass = f"0,{HORIZON - 150} 330,{HORIZON - 108} 340,{HORIZON + 30} 0,{HORIZON + 58}"
add(f'<polygon points="{glass}" fill="url(#glass)"/>')
# light spilling out across the ground in front of it
add(f'<polygon points="0,{HORIZON + 58} 340,{HORIZON + 30} 430,{HORIZON + 70} 0,{HORIZON + 150}" fill="url(#spill)" opacity="0.4" filter="url(#blurBig)"/>')
# mullions: thin vertical lines in the glass, closer together with distance
x = 8
while x < 330:
    t = x / 330
    top = HORIZON - 150 + 42 * t
    bot = HORIZON + 58 - 28 * t
    add(f'<line x1="{x:.0f}" y1="{top:.0f}" x2="{x:.0f}" y2="{bot:.0f}" stroke="#7aa0cf" stroke-width="1" opacity="0.6"/>')
    x += 34 - 18 * t
# a horizontal transom line
add(f'<line x1="0" y1="{HORIZON - 40}" x2="335" y2="{HORIZON - 28}" stroke="#7aa0cf" stroke-width="1" opacity="0.5"/>')
# branching columns: a trunk splitting into a V that holds up the roof
for cx, base, scale in ((70, HORIZON + 52, 1.0), (190, HORIZON + 43, 0.85), (290, HORIZON + 34, 0.72)):
    split = base - 95 * scale
    roof_l = HORIZON - 168 + 0.13 * (cx - 50)
    add(f'<line x1="{cx}" y1="{base}" x2="{cx}" y2="{split:.0f}" stroke="#9fb6da" stroke-width="{4 * scale:.1f}"/>')
    for dx in (-48, 48):
        add(f'<line x1="{cx}" y1="{split:.0f}" x2="{cx + dx * scale:.0f}" y2="{roof_l + 0.13 * dx * scale:.0f}" '
            f'stroke="#9fb6da" stroke-width="{3 * scale:.1f}"/>')
# the roof: a thin dark slab overhanging the glass, tilted towards the vanishing point
add(f'<polygon points="-10,{HORIZON - 176} 378,{HORIZON - 120} 378,{HORIZON - 112} -10,{HORIZON - 160}" fill="#0d1436"/>')
add(f'<polygon points="-10,{HORIZON - 160} 378,{HORIZON - 112} 378,{HORIZON - 109} -10,{HORIZON - 154}" fill="#e9f4ff" opacity="0.8"/>')

# Lamps receding to the right, getting smaller and closer together
x, s = 455, 1.0
while x < W + 10 and s > 0.15:
    base = HORIZON + 26 * s
    top = base - 120 * s
    add(f'<line x1="{x:.0f}" y1="{base:.0f}" x2="{x:.0f}" y2="{top:.0f}" stroke="#0b1230" stroke-width="{max(1, 3 * s):.1f}"/>')
    style = f"--d:{rng.uniform(2.5, 5):.1f}s;--o:-{rng.uniform(0, 4):.1f}s"
    add(f'<g class="lamp" style="{style}"><circle cx="{x:.0f}" cy="{top:.0f}" r="{34 * s:.0f}" fill="url(#halo)"/>'
        f'<circle cx="{x:.0f}" cy="{top:.0f}" r="{max(1.2, 4 * s):.1f}" fill="#fff8e6"/></g>')
    x += 95 * s
    s *= 0.78

# A pair of distant tail lights near the pavilion, the only warm red in the scene
for dx in (0, 14):
    add(f'<circle cx="{372 + dx}" cy="{HORIZON + 14}" r="7" fill="url(#tail)"/>'
        f'<circle cx="{372 + dx}" cy="{HORIZON + 14}" r="1.6" fill="#ffd0c8"/>')

add("</svg>")
Path(__file__).resolve().parent.parent.joinpath("css", "scene.svg").write_text("\n".join(out))
print("wrote css/scene.svg")
