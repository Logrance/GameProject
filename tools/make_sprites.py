"""Builds the game's sprites from the holiday-goer artwork.

Run:  python3 tools/make_sprites.py
Input:  art/holiday.png (120x120 pixel art, the full character)
        (art/detective.png is the earlier character, same pose)
Output (same filenames the game already loads):
  css/newbod.png .. css/newbod5.png   player frames: torso, +right arm, +right leg,
                                      +left arm, +left leg, +head (missing parts
                                      shown as faint ghosts)
  css/block1.png .. css/block5.png    falling parts in collection order
  css/block6.png                      art/axe.png if present, else a generated pixel axe
"Right" means the character's right, which is on the viewer's left.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art" / "holiday.png"
OUT = ROOT / "css"

BLOCK_W, BLOCK_H = 60, 90
GHOST_ALPHA = 0.16


def part_of(x, y, rgba):
    """Which body part a pixel belongs to, by position on the 120x120 sprite."""
    if y <= 30:
        return "head"                       # hat, face, neck
    if 31 <= y <= 82:
        # the sleeve seams run down x=42 and diagonally out from x=63 on the other side;
        # the hands hang at y 60-80 (the watch sits on the left wrist)
        if x <= (41 if y < 56 else 39):    # below the sleeve the shirt's edge is at x=40
            return "right_arm"
        if x > 63 + (y - 33) * 0.25 and (y < 60 or x > 70):
            return "left_arm"
    if y >= 95:                             # below the shorts: bare legs and flip-flops
        return "right_leg" if x <= 57 else "left_leg"
    return "torso"                          # shirt and shorts


def split(src):
    parts = {name: Image.new("RGBA", src.size) for name in
             ("torso", "right_arm", "right_leg", "left_arm", "left_leg", "head")}
    px = src.load()
    for y in range(src.height):
        for x in range(src.width):
            if px[x, y][3]:
                parts[part_of(x, y, px[x, y])].putpixel((x, y), px[x, y])
    return parts


def ghost(img):
    """A faint, colourless version of a part, like the pencil ghosts in the old frames."""
    g = img.convert("LA").convert("RGBA")
    alpha = g.getchannel("A").point(lambda a: int(a * GHOST_ALPHA))
    g.putalpha(alpha)
    return g


def frame(parts, have):
    canvas = Image.new("RGBA", (120, 120))
    for name, img in parts.items():
        canvas.alpha_composite(img if name in have else ghost(img))
    return canvas


def boxed(img, scale=1):
    """Crop a part to its pixels and centre it in a 60x90 falling-block sprite."""
    crop = img.crop(img.getbbox())
    if scale != 1:
        crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
    box = Image.new("RGBA", (BLOCK_W, BLOCK_H))
    box.alpha_composite(crop, ((BLOCK_W - crop.width) // 2, (BLOCK_H - crop.height) // 2))
    return box


def axe():
    """A small pixel axe drawn on a grid of 2x2 'art pixels', with a red danger outline."""
    art = [
        "........OOOO.",
        ".......OSSSSO",
        "......OSWSSSO",
        ".....OSWSSSSO",
        "....OSSSSSSO.",
        "....OSSSSSO..",
        "...OHOSSSO...",
        "...OHHOOO....",
        "..OHHO.......",
        "..OHO........",
        ".OHHO........",
        ".OHO.........",
        "OHHO.........",
        "OHO..........",
        "OHO..........",
        "OOO..........",
    ]
    colours = {"O": (26, 15, 56, 255), "S": (170, 182, 205, 255), "W": (240, 246, 255, 255),
               "H": (181, 112, 46, 255)}
    k = 3
    w, h = len(art[0]) * k, len(art) * k
    img = Image.new("RGBA", (w + 4, h + 4))
    for r, row in enumerate(art):
        for c, ch in enumerate(row):
            if ch in colours:
                for dy in range(k):
                    for dx in range(k):
                        img.putpixel((2 + c * k + dx, 2 + r * k + dy), colours[ch])
    # red glow outline: any empty pixel touching the drawing
    glow = Image.new("RGBA", img.size)
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y))[3] == 0 and any(
                    0 <= x + dx < img.width and 0 <= y + dy < img.height and img.getpixel((x + dx, y + dy))[3]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                glow.putpixel((x, y), (255, 79, 79, 255))
    glow.alpha_composite(img)
    return glow


def main():
    src = Image.open(SRC).convert("RGBA")
    parts = split(src)
    order = ["right_arm", "right_leg", "left_arm", "left_leg", "head"]

    have = {"torso"}
    frame(parts, have).save(OUT / "newbod.png")
    for i, name in enumerate(order, start=1):
        have.add(name)
        frame(parts, have).save(OUT / f"newbod{i}.png")

    for i, name in enumerate(order, start=1):
        boxed(parts[name]).save(OUT / f"block{i}.png")
    axe_art = ROOT / "art" / "axe.png"            # the hand-made axe, already 60x90
    (Image.open(axe_art).convert("RGBA") if axe_art.exists() else boxed(axe())).save(OUT / "block6.png")
    print("wrote 6 player frames and 6 block sprites to css/")


if __name__ == "__main__":
    main()
