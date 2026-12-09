#!/usr/bin/env python3
"""Export Ansel's painted sprite sheets into the hero's strips under Assets/Art/Sprites/hero/.

The sources are the owner's eight sheets in sheets/ (idle, run, jump, falling, attack,
hurt, death, heal): JPGs of the figure on a flat magenta ground, the frames side by side
but not on a grid. For each sheet:

- the magenta is keyed out and the pink the JPG left on the edges is taken out of the
  colours (a pixel keeps only as much red and blue as it has green above it);
- the figures are found as the sheet's largest connected shapes, one per frame, and every
  smaller piece (the dropped sword, a sparkle) goes with the figure nearest it;
- every sheet is drawn at its own size, so each is scaled by its sword: the blade is the
  same length in every frame, and the idle sheet's figure, hair to soles, is TALL pixels;
- each frame is scaled onto a FRAME_W x FRAME_H work canvas with his soles on row FOOT and the
  middle of his body on the centre column (the death strip keeps his front foot still
  while he falls back, and the airborne frames keep his body at the standing height), and
  is checked to lie inside the canvas, the sword's tip included.

The strips the player script plays are then made from those frames (STRIPS), each cut to
the box its frames fit in, the hero entry in sprites.json is rewritten and the strips'
.meta files are written again (same GUIDs, bilinear with mipmaps, no compression). Run tools/unity/build_prefabs.py after it so
Player.prefab holds the new frames.

    python3 tools/hero_ansel/export_sheets.py
    python3 tools/hero_ansel/export_sheets.py --out scratch/sprites   # write somewhere else
    python3 tools/hero_ansel/export_sheets.py --preview preview.png   # also a contact sheet

This replaces the crowned knight that tools/hero_knight/export.py wrote; running that
script again puts the knight back. Needs Python 3 with Pillow and NumPy.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "unity"))
import unity_meta  # noqa: E402

SPRITES = os.path.join(unity_meta.ASSETS, "Art", "Sprites")
SHEETS = os.path.join(HERE, "sheets")

# He stands 2.5 tiles tall, as the knight before him did, drawn at 480 px: finer than the
# sheets' own painted pixel (about 290 of them hair to soles) and than a 4K screen shows
# him, so nothing the owner drew is lost, at a texture size the game can afford.
PPU = 192  # his pixels a tile
TALL = 480  # px from the top of his hair to his soles standing: 2.5 tiles
FRAME_W, FRAME_H = 1152, 864  # the work canvas: room for the raised sword and for him lying down
FOOT = 840  # the row his soles stand on
PAD = 6  # px kept clear around a strip's frames when its box is cut
MAX_TEXTURE = 4096  # Unity's import limit (maxTextureSize): longer strips wrap into rows
KEY = 90  # a pixel whose red and blue both stand this far above its green is ground
WORK = 4  # the figures are found on the sheet taken every WORK pixels
DEATH_FOOT = 144  # px right of the centre where his front foot stays while he dies

# Frames per sheet, and the frames whose sword lies flat enough to measure.
SHEET_FRAMES = {
    "idle": (4, [0, 1, 2, 3]),
    "run": (6, [0, 1, 2, 3, 4, 5]),
    "jump": (4, [0, 1, 2, 3]),
    "falling": (2, [0, 1]),
    "attack": (5, [0, 1, 2, 3, 4]),
    "hurt": (2, [0, 1]),
    "death": (6, [0, 1, 2]),
    "heal": (4, [0, 3]),
}
AIRBORNE = {("jump", 1), ("jump", 2), ("jump", 3), ("falling", 0), ("falling", 1)}

# Each strip the player script plays: its frames as (sheet, frame), fps and whether it loops.
# Moves with no painted sheet yet borrow the nearest painted pose; PlayerSprite tints them.
STRIPS = {
    "idle": ([("idle", i) for i in range(4)], 6, True),
    "run": ([("run", i) for i in range(6)], 10, True),
    "skid": ([("jump", 0)], 1, False),
    "jump": ([("jump", 1), ("jump", 2), ("jump", 3)], 8, False),  # posed: rising, top, past it
    "fall": ([("falling", 0), ("falling", 1)], 6, True),
    "land": ([("jump", 0), ("idle", 0)], 15, False),
    "dash": ([("run", 2), ("run", 5)], 12, True),
    "wall": ([("falling", 0), ("falling", 1)], 6, True),
    "glide": ([("falling", 1), ("falling", 0)], 4, True),
    "double_jump": ([("jump", 1), ("jump", 2), ("jump", 3), ("jump", 2)], 20, False),
    "attack": ([("attack", i) for i in range(5)], 18, False),  # 5 frames in attackTime (0.28 s)
    "cast": ([("attack", 0), ("attack", 2), ("attack", 4)], 14, False),
    "slam": ([("attack", 1), ("attack", 3)], 1, False),  # posed: falling, landed
    "hurt": ([("hurt", 0), ("hurt", 1)], 10, False),
    "heal": ([("heal", i) for i in range(4)], 6, False),  # 4 frames inside healTime (0.7 s)
    "death": ([("death", i) for i in range(6)], 8, False),
}


def key(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The figure's mask and its colours with the magenta spill taken out."""
    rgb = rgb.astype(np.int32)
    spill = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]
    solid = spill < KEY
    clean = rgb.copy()
    excess = np.clip(spill, 0, None)
    clean[..., 0] -= excess
    clean[..., 2] -= excess
    return solid, np.clip(clean, 0, 255).astype(np.uint8)


def shapes(mask: np.ndarray) -> tuple[np.ndarray, list[tuple[int, int, tuple[int, int, int, int]]]]:
    """Connected shapes (8 neighbours): a label image and (label, size, box x0 y0 x1 y1)."""
    h, w = mask.shape
    labels = np.zeros((h, w), np.int32)
    found = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if labels[y0, x0]:
            continue
        n = len(found) + 1
        labels[y0, x0] = n
        queue = deque([(y0, x0)])
        size, box = 0, [x0, y0, x0, y0]
        while queue:
            y, x = queue.popleft()
            size += 1
            box = [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not labels[yy, xx]:
                        labels[yy, xx] = n
                        queue.append((yy, xx))
        found.append((n, size, (box[0], box[1], box[2] + 1, box[3] + 1)))
    return labels, found


def blade_length(rgb: np.ndarray, mask: np.ndarray) -> float:
    """The length of the longest steel-grey shape in a frame: its sword."""
    rgb = rgb.astype(np.int32)
    grey = mask & (rgb.max(-1) - rgb.min(-1) < 28) & (rgb.max(-1) > 115)
    labels, found = shapes(grey[::2, ::2])
    if not found:
        return 0.0
    biggest = max(found, key=lambda f: f[1])[0]
    ys, xs = np.nonzero(labels == biggest)
    points = np.stack([xs, ys], 1).astype(float) * 2
    points -= points.mean(0)
    axis = np.linalg.svd(points, full_matrices=False)[2][0]
    along = points @ axis
    return float(along.max() - along.min())


def frames_of(name: str) -> list[tuple[np.ndarray, np.ndarray]]:
    """A sheet's frames, left to right, each as (colours, mask) cut to its box."""
    count, _ = SHEET_FRAMES[name]
    solid, clean = key(np.asarray(Image.open(os.path.join(SHEETS, f"{name}.jpg")).convert("RGB")))
    labels, found = shapes(solid[::WORK, ::WORK])
    found.sort(key=lambda f: -f[1])
    figures, pieces = found[:count], found[count:]
    assert len(figures) == count, f"{name}: {len(figures)} figures, wanted {count}"
    owner = {f[0]: f[0] for f in figures}
    for n, _, (x0, y0, x1, y1) in pieces:

        def gap(fig):
            fx0, fy0, fx1, fy1 = fig[2]
            return max(fx0 - x1, x0 - fx1, 0) ** 2 + max(fy0 - y1, y0 - fy1, 0) ** 2

        owner[n] = min(figures, key=gap)[0]
    full = np.zeros(solid.shape, np.int32)
    small = np.zeros(labels.shape, np.int32)
    for n, o in owner.items():
        small[labels == n] = o
    # Each full-size pixel goes with the figure its work-size cell belongs to; the work
    # mask misses thin lines between samples, so a pixel also looks at its neighbours.
    up = np.kron(small, np.ones((WORK, WORK), np.int32))[: solid.shape[0], : solid.shape[1]]
    pad = np.zeros((solid.shape[0] + 2 * WORK, solid.shape[1] + 2 * WORK), np.int32)
    pad[WORK:-WORK, WORK:-WORK] = up
    for dy in range(-WORK, WORK + 1, WORK):
        for dx in range(-WORK, WORK + 1, WORK):
            shifted = pad[WORK + dy : WORK + dy + full.shape[0], WORK + dx : WORK + dx + full.shape[1]]
            full = np.where(full == 0, shifted, full)
    full[~solid] = 0
    out = []
    for n in sorted((f[0] for f in figures), key=lambda n: np.nonzero(small == n)[1].mean()):
        mine = full == n
        ys, xs = np.nonzero(mine)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out.append((clean[y0:y1, x0:x1], mine[y0:y1, x0:x1]))
    return out


def shrink(rgb: np.ndarray, mask: np.ndarray, scale: float) -> np.ndarray:
    """A cut frame at game scale as RGBA: area-averaged with premultiplied alpha, hard alpha."""
    h, w = mask.shape
    size = (max(1, round(w * scale)), max(1, round(h * scale)))
    alpha = mask.astype(float)
    pre = np.concatenate([rgb.astype(float) / 255 * alpha[..., None], alpha[..., None]], -1)
    small = np.asarray(Image.fromarray((pre * 255).round().astype(np.uint8)).resize(size, Image.BOX)).astype(float) / 255
    a = small[..., 3:4]
    colour = np.where(a > 0, small[..., :3] / np.maximum(a, 1e-6), 0)
    solid = a[..., 0] > 0.45
    out = np.zeros((size[1], size[0], 4), np.uint8)
    out[solid, :3] = (np.clip(colour[solid], 0, 1) * 255).round().astype(np.uint8)
    out[solid, 3] = 255
    return out


def body_centre(img: np.ndarray) -> tuple[float, float]:
    """The middle of his body, the steel left out: (column, row)."""
    rgb = img[..., :3].astype(np.int32)
    body = (img[..., 3] > 0) & ~((rgb.max(-1) - rgb.min(-1) < 28) & (rgb.max(-1) > 115))
    ys, xs = np.nonzero(body)
    return float(xs.mean()), float(ys.mean())


def front_foot(img: np.ndarray) -> int:
    """The column of his foremost toe: the rightmost body pixel in his lowest quarter."""
    solid = img[..., 3] > 0
    rows = np.nonzero(solid.any(1))[0]
    low = rows.max() - (rows.max() - rows.min()) // 4
    rgb = img[low:, :, :3].astype(np.int32)
    body = solid[low:] & ~((rgb.max(-1) - rgb.min(-1) < 28) & (rgb.max(-1) > 115))
    return int(np.nonzero(body.any(0))[0].max())


def place(img: np.ndarray, name: str, index: int, stand_centre_row: float) -> np.ndarray:
    """A shrunk frame on the canvas, his soles (or body) where every other frame has them."""
    h, w = img.shape[:2]
    cx, cy = body_centre(img)
    left = round(FRAME_W / 2 - cx)
    if name == "death":
        left = FRAME_W // 2 + DEATH_FOOT - front_foot(img)
    if (name, index) in AIRBORNE:
        top = round(stand_centre_row - cy)
        top = min(top, FOOT - h)  # never below the ground line
    else:
        top = FOOT - h
    assert 1 <= left and left + w <= FRAME_W - 1, f"{name} {index}: {w} px wide at {left}, off the canvas"
    assert 1 <= top and top + h <= FOOT, f"{name} {index}: {h} px tall at {top}, off the canvas"
    canvas = np.zeros((FRAME_H, FRAME_W, 4), np.uint8)
    canvas[top : top + h, left : left + w] = img
    return canvas


def build() -> dict[tuple[str, int], np.ndarray]:
    """Every sheet's frames on the canvas, keyed by (sheet, frame)."""
    cut = {name: frames_of(name) for name in SHEET_FRAMES}
    blades = {name: float(np.median([blade_length(*cut[name][i]) for i in SHEET_FRAMES[name][1]])) for name in SHEET_FRAMES}
    idle_tall = float(np.median([mask.shape[0] for _, mask in cut["idle"]]))
    unit = TALL / idle_tall * blades["idle"]  # scale x blade = this, on every sheet
    placed = {}
    stand = shrink(*cut["idle"][0], unit / blades["idle"])
    stand_centre_row = FOOT - stand.shape[0] + body_centre(stand)[1]
    for name, frames in cut.items():
        scale = unit / blades[name]
        for i, (rgb, mask) in enumerate(frames):
            placed[(name, i)] = place(shrink(rgb, mask, scale), name, i, stand_centre_row)
    return placed


def strip(frames: list[np.ndarray]) -> tuple[Image.Image, dict]:
    """A strip's frames cut to the box all of them fit in (PAD clear around it), left to
    right, wrapped into rows when the strip would be wider than MAX_TEXTURE; and the
    sprites.json fields that slice it (frame size, origin, columns)."""
    solid = np.any([f[..., 3] > 0 for f in frames], 0)
    ys, xs = np.nonzero(solid)
    # The box is symmetric about the centre column so the pivot stays mid-frame.
    half = max(FRAME_W // 2 - xs.min(), xs.max() + 1 - FRAME_W // 2) + PAD
    x0, x1 = FRAME_W // 2 - half, FRAME_W // 2 + half
    y0, y1 = max(0, ys.min() - PAD), FOOT + PAD
    assert x0 >= 0 and x1 <= FRAME_W, "a frame reaches the work canvas's edge"
    cut = [f[y0:y1, x0:x1] for f in frames]
    w, h = x1 - x0, y1 - y0
    columns = min(len(cut), MAX_TEXTURE // w)
    rows = -(-len(cut) // columns)
    assert rows * h <= MAX_TEXTURE, "a strip does not fit in one texture"
    sheet = np.zeros((rows * h, columns * w, 4), np.uint8)
    for i, frame in enumerate(cut):
        row, column = divmod(i, columns)
        sheet[row * h : (row + 1) * h, column * w : (column + 1) * w] = frame
    fields = {"frame_size": [int(w), int(h)], "origin": [int(half), int(FOOT - y0)]}
    if rows > 1:
        fields["columns"] = columns
    return Image.fromarray(sheet), fields


def preview(placed: dict[tuple[str, int], np.ndarray], path: str) -> None:
    """Every frame on a grey ground at half size, a sheet a row, the ground line and centre marked."""
    rows = []
    for name, (count, _) in SHEET_FRAMES.items():
        row = np.full((FRAME_H, FRAME_W * 6, 4), (70, 74, 84, 255), np.uint8)
        for i in range(count):
            cell = row[:, i * FRAME_W : (i + 1) * FRAME_W]
            cell[FOOT, :] = (140, 200, 140, 255)
            cell[:, FRAME_W // 2] = (140, 140, 200, 255)
            img = placed[(name, i)]
            solid = img[..., 3] > 0
            cell[solid] = img[solid]
            cell[:, 0] = (30, 30, 30, 255)
        rows.append(row)
    sheet = Image.fromarray(np.concatenate(rows, 0))
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.BOX).save(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", default=SPRITES, help="the sprites folder to write into (default: Assets/Art/Sprites)")
    parser.add_argument("--preview", help="also write a contact sheet of every frame here")
    args = parser.parse_args()
    out_root = os.path.abspath(args.out)
    out_dir = os.path.join(out_root, "hero")
    os.makedirs(out_dir, exist_ok=True)
    placed = build()
    if args.preview:
        preview(placed, args.preview)
    entry = {
        "frame_size": [FRAME_W, FRAME_H],
        "origin": [FRAME_W // 2, FOOT],
        "anchor": "feet",
        "ppu": PPU,
        "filter": "bilinear",
        "animations": {},
    }
    for name, (frames, fps, loop) in STRIPS.items():
        file_name = f"hero_{name}.png"
        image, fields = strip([placed[f] for f in frames])
        image.save(os.path.join(out_dir, file_name), optimize=True)
        entry["animations"][name] = {"file": file_name, "frames": len(frames), "fps": fps, "loop": loop, **fields}
    spec_path = os.path.join(out_root, "sprites.json")
    source = spec_path if os.path.exists(spec_path) else os.path.join(SPRITES, "sprites.json")
    with open(source, encoding="utf-8") as handle:
        spec = json.load(handle)
    spec["hero"] = entry
    with open(spec_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(spec, handle, indent=2)
        handle.write("\n")
    # The strips' slicing follows the entry: their .meta files are written again (same GUIDs).
    for name in STRIPS:
        path = os.path.join(out_dir, f"hero_{name}.png")
        if unity_meta.inside_assets(path) and os.path.exists(path + ".meta"):
            os.remove(path + ".meta")
        unity_meta.ensure_meta(path)
    unity_meta.ensure_meta(spec_path)
    print(f"hero: {len(STRIPS)} strips, {TALL} px tall at {PPU} px a unit, from {len(SHEET_FRAMES)} sheets")


if __name__ == "__main__":
    main()
