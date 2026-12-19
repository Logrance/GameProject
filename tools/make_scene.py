"""Builds the pixel-art blue-hour backdrop for the 800x900 board.

Run:  python3 tools/make_scene.py      (needs Google Chrome and Pillow)

Two layers, both on a 4px pixel grid (200x225 art pixels shown at 800x900):
  css/scene.png     the still scene: sky, gentle mountains, glowing glass
                    pavilion, lamp posts, open forecourt. Drawn as an SVG,
                    rendered by headless Chrome, then shrunk to 200x225 and
                    colour-reduced so it becomes real pixel art.
  css/scene_fx.svg  everything that moves, drawn straight onto the same grid:
                    twinkling stars, flickering lamp glows, and a small plane
                    crossing the sky with blinking lights.
"""
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

W, H = 800, 900
PX = 4                     # one art pixel = 4 screen pixels
GW, GH = W // PX, H // PX  # 200 x 225 grid
HORIZON = 640
COLOURS = 40               # palette size for the still layer (gives retro banding)

rng = random.Random(5)


def lamps():
    """Lamp positions (x, top of post, scale), receding to the right."""
    out, x, s = [], 455, 1.0
    while x < W + 10 and s > 0.15:
        base = HORIZON + 26 * s
        out.append((x, base, base - 120 * s, s))
        x += 95 * s
        s *= 0.78
    return out


def ridge(seed, height, rough):
    """A hill line as polygon points: an even overall height, with midpoint
    displacement adding small, uneven peaks. height = tallest rise above the horizon."""
    r = random.Random(seed)
    # broad shape: control points every ~130px, joined with straight lines
    xs = list(range(0, W + 131, 130))
    # a fairly even height all the way across (no big rises or flat stretches)
    ys = [r.uniform(0.75, 1.0) * height for _ in xs]
    pts = [(x, y) for x, y in zip(xs, ys)]
    # add detail: split each segment and nudge the midpoint, smaller each pass
    amp = rough
    for _ in range(4):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            out.append((x0, y0))
            out.append(((x0 + x1) / 2, (y0 + y1) / 2 + r.uniform(-amp, amp)))
        out.append(pts[-1])
        pts, amp = out, amp * 0.6
    return " ".join(f"{x:.0f},{HORIZON - max(4, y):.0f}" for x, y in pts if x <= W + 20)



def pines(seed, colour):
    """A loose treeline of small pines, drawn as stepped triangles on the 4px grid
    so they stay crisp once the scene is pixelated."""
    r = random.Random(seed)
    o = []
    base = HORIZON - 8                       # they stand on the dark horizon band
    x = -8
    while x < W + 8:
        if r.random() < 0.12:                # the odd gap in the trees
            x += PX * r.randint(2, 5)
            continue
        h = r.randint(3, 8)                  # tree height in art pixels
        cx = x // PX * PX
        for k in range(h):                   # one 4px row at a time, narrowing to a point
            half = max(0, round((h - k) * 0.35 - 0.2))
            o.append(f'<rect x="{cx - half * PX}" y="{base - (k + 1) * PX}" width="{(2 * half + 1) * PX}" height="{PX}" fill="{colour}"/>')
        x += PX * r.randint(2, 4)
    return "".join(o)


# ---------------------------------------------------------------- still layer
def still_svg():
    o = []
    add = o.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    add("""<defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#0a1230"/><stop offset="0.35" stop-color="#16246a"/>
        <stop offset="0.62" stop-color="#2a3c8c"/><stop offset="0.71" stop-color="#3d55a2"/>
      </linearGradient>
      <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#121a3a"/><stop offset="0.35" stop-color="#0b1128"/><stop offset="1" stop-color="#05081a"/>
      </linearGradient>
      <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#ffffff"/><stop offset="0.6" stop-color="#dff1ff"/><stop offset="1" stop-color="#a9cdf2"/>
      </linearGradient>
      <linearGradient id="spill" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#cfe6ff" stop-opacity="0.45"/><stop offset="1" stop-color="#cfe6ff" stop-opacity="0"/>
      </linearGradient>
      <filter id="blurBig" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter>
    </defs>""")
    add(f'<rect width="{W}" height="{HORIZON + 5}" fill="url(#sky)"/>')

    # one mountain range along the horizon, an even height with a natural outline
    add(f'<polygon points="{ridge(11, 84, 9)} {W},{HORIZON} 0,{HORIZON}" fill="#2a3c84"/>')
    # and a dark band of pine trees along its foot
    add(pines(seed=4, colour="#1a2350"))
    add(f'<rect x="0" y="{HORIZON - 9}" width="{W}" height="14" fill="#1a2350"/>')

    # the forecourt and one faint kerb line
    add(f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#ground)"/>')
    add(f'<path d="M0,{HORIZON + 95} L{W},{HORIZON + 22}" stroke="#7f95d6" stroke-width="4" opacity="0.3"/>')

    # the pavilion: glowing glass under a thin floating roof
    add(f'<polygon points="0,{HORIZON + 58} 340,{HORIZON + 30} 430,{HORIZON + 70} 0,{HORIZON + 150}" '
        f'fill="url(#spill)" opacity="0.4" filter="url(#blurBig)"/>')
    add(f'<polygon points="0,{HORIZON - 150} 330,{HORIZON - 108} 340,{HORIZON + 30} 0,{HORIZON + 58}" fill="url(#glass)"/>')
    x = 8
    while x < 330:
        t = x / 330
        add(f'<line x1="{x:.0f}" y1="{HORIZON - 150 + 42 * t:.0f}" x2="{x:.0f}" y2="{HORIZON + 58 - 28 * t:.0f}" '
            f'stroke="#7aa0cf" stroke-width="3" opacity="0.6"/>')
        x += 40 - 18 * t
    for cx, base, scale in ((70, HORIZON + 52, 1.0), (190, HORIZON + 43, 0.85), (290, HORIZON + 34, 0.72)):
        split = base - 95 * scale
        roof = HORIZON - 168 + 0.13 * (cx - 50)
        add(f'<line x1="{cx}" y1="{base}" x2="{cx}" y2="{split:.0f}" stroke="#9fb6da" stroke-width="{6 * scale:.1f}"/>')
        for dx in (-48, 48):
            add(f'<line x1="{cx}" y1="{split:.0f}" x2="{cx + dx * scale:.0f}" y2="{roof + 0.13 * dx * scale:.0f}" '
                f'stroke="#9fb6da" stroke-width="{5 * scale:.1f}"/>')
    add(f'<polygon points="-10,{HORIZON - 178} 378,{HORIZON - 122} 378,{HORIZON - 110} -10,{HORIZON - 158}" fill="#0d1436"/>')
    add(f'<polygon points="-10,{HORIZON - 158} 378,{HORIZON - 110} 378,{HORIZON - 106} -10,{HORIZON - 152}" fill="#e9f4ff"/>')

    # lamp posts (their glow is on the animated layer)
    for x, base, top, s in lamps():
        add(f'<line x1="{x:.0f}" y1="{base:.0f}" x2="{x:.0f}" y2="{top:.0f}" stroke="#0b1230" stroke-width="{max(4, 5 * s):.0f}"/>')

    add("</svg>")
    return "\n".join(o)


def render_still():
    with tempfile.TemporaryDirectory() as tmp:
        svg = Path(tmp, "still.svg")
        png = Path(tmp, "still.png")
        svg.write_text(still_svg())
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={W},{H}", f"--screenshot={png}", svg.as_uri()],
                       check=True, capture_output=True)
        full = Image.open(png).convert("RGB").crop((0, 0, W, H))
    small = full.resize((GW, GH), Image.BOX)
    pixel = small.quantize(colors=COLOURS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pixel.convert("RGB").save(ROOT / "css" / "scene.png")


# ------------------------------------------------------------- animated layer
def fx_svg():
    o = []
    add = o.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GW} {GH}" width="{W}" height="{H}" shape-rendering="crispEdges">')
    add("""<style>
      .tw    { animation: tw var(--d) steps(2) infinite alternate; animation-delay: var(--o); }
      .lamp  { animation: lamp var(--d) steps(3) infinite alternate; animation-delay: var(--o); }
      .plane { animation: fly 48s steps(240) infinite; }
      .blink { animation: blink 1.2s steps(1) infinite; }
      .strobe{ animation: blink 1.2s steps(1) infinite; animation-delay: -0.6s; }
      @keyframes tw    { from { opacity: var(--a); } to { opacity: 0.15; } }
      @keyframes lamp  { from { opacity: 1; } to { opacity: 0.6; } }
      @keyframes fly   { from { transform: translate(-20px, 0); } to { transform: translate(220px, -18px); } }
      @keyframes blink { 0% { opacity: 1; } 50% { opacity: 0; } }
    </style>""")

    # stars: single pixels, a few brighter crosses
    for _ in range(34):
        x, y = rng.randrange(0, GW), int((rng.random() ** 1.6) * 70)
        a = round(rng.uniform(0.35, 0.85), 2)
        style = f"--a:{a};--d:{rng.uniform(1.5, 4):.1f}s;--o:-{rng.uniform(0, 4):.1f}s"
        add(f'<rect class="tw" style="{style}" x="{x}" y="{y}" width="1" height="1" fill="#e8eeff" opacity="{a}"/>')
    for x, y in ((150, 14), (40, 30)):
        add(f'<g class="tw" style="--a:0.9;--d:3s;--o:-1s" fill="#fff6e0">'
            f'<rect x="{x}" y="{y}" width="1" height="1"/><rect x="{x - 1}" y="{y}" width="3" height="1" opacity="0.4"/>'
            f'<rect x="{x}" y="{y - 1}" width="1" height="3" opacity="0.4"/></g>')

    # lamp glows: a bright pixel with a stepped halo around it
    for x, base, top, s in lamps():
        gx, gy = round(x / PX), round(top / PX)
        r = max(1, round(5 * s))
        style = f"--d:{rng.uniform(2, 4):.1f}s;--o:-{rng.uniform(0, 3):.1f}s"
        add(f'<g class="lamp" style="{style}">')
        for k in range(r, 0, -1):          # rounded rings: two overlapping rects make a pixel octagon
            a = 0.10 + 0.05 * (r - k)
            add(f'<rect x="{gx - k}" y="{gy - k + 1}" width="{2 * k + 1}" height="{2 * k - 1}" fill="#ffe2a8" opacity="{a}"/>')
            if k > 1:
                add(f'<rect x="{gx - k + 1}" y="{gy - k}" width="{2 * k - 1}" height="1" fill="#ffe2a8" opacity="{a}"/>')
                add(f'<rect x="{gx - k + 1}" y="{gy + k}" width="{2 * k - 1}" height="1" fill="#ffe2a8" opacity="{a}"/>')
        add(f'<rect x="{gx}" y="{gy}" width="1" height="1" fill="#fff8e6"/></g>')

    # a pair of distant red tail lights by the pavilion
    for gx in (93, 96):
        add(f'<rect x="{gx}" y="{(HORIZON + 12) // PX}" width="1" height="1" fill="#ff4f4f"/>')

    # a small plane crossing the sky, climbing gently, with nav lights
    add('<g class="plane"><g transform="translate(0 48)">')
    # a side-on airliner heading right: tall swept fin, white body with a teal
    # belly, the wing seen edge-on as a long line, engine pods hanging below
    LIVERY, LIVERY_DARK, WING = "#2a8796", "#1c5f6c", "#5cc3d0"
    BODY, BODY_SHADE, GREY, INTAKE = "#eef2fa", "#c9d0e0", "#d3d9e6", "#2c3350"
    plane = [  # (x, y, w, h, colour): long and slim, 30px nose to tail, 3px body
        (4, 0, 2, 1, LIVERY_DARK),          # tail fin, swept back
        (4, 1, 3, 1, LIVERY_DARK),
        (4, 2, 4, 1, LIVERY_DARK),
        (4, 3, 5, 1, LIVERY_DARK),          # fin root
        (9, 3, 19, 1, BODY_SHADE),          # roof line
        (3, 4, 26, 1, BODY),                # fuselage with the windows
        (4, 5, 25, 1, LIVERY),              # teal belly
        (28, 3, 1, 1, BODY_SHADE),          # rounded nose
        (29, 4, 1, 1, BODY_SHADE),
        (0, 5, 16, 1, WING),                # wing, edge-on, reaching back past the tail
        (10, 6, 3, 1, GREY),                # near engine pod
        (13, 6, 1, 1, INTAKE),
        (19, 6, 2, 1, GREY),                # far engine pod
        (21, 6, 1, 1, INTAKE),
        (26, 4, 2, 1, INTAKE),              # cockpit window
    ]
    for x, y, w, h, c in plane:
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    for wx in range(9, 24, 2):              # cabin windows, soft so the slim body still reads as one piece
        add(f'<rect x="{wx}" y="4" width="1" height="1" fill="#8fa3c8"/>')
    add('<rect class="blink" x="0" y="6" width="1" height="1" fill="#ff4f4f"/>')     # red wingtip light
    add('<rect class="strobe" x="4" y="-1" width="1" height="1" fill="#ffffff"/>')   # white strobe on the fin
    add("</g></g>")
    add("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    render_still()
    (ROOT / "css" / "scene_fx.svg").write_text(fx_svg())
    print("wrote css/scene.png (200x225 pixel art) and css/scene_fx.svg")
