#!/usr/bin/env python3
"""生成 iOS AppIcon.appiconset（棋盘黄底 + 黑白四子），写入 gen/apple。

用法（在 ios init 之后执行）：
    python3 src-tauri/icons/ios/gen_ios_icons.py src-tauri/gen/apple

依赖：Pillow。iOS 图标要求不透明、直角（圆角由系统裁切）。
"""
import glob
import json
import os
import sys
from PIL import Image, ImageDraw

BG = (243, 206, 62, 255)
LINE = (45, 38, 22, 255)
BLACK_STONE = (28, 28, 28, 255)
WHITE_STONE = (250, 250, 248, 255)
STROKE = (20, 20, 20, 255)

DP = 108
STONE_OFFSET_DP = 16.0
STONE_R_DP = 12.8

SIZES = [20, 29, 40, 58, 60, 76, 80, 87, 120, 152, 167, 180, 1024]

ENTRIES = [
    ("iphone", "20x20", "2x", 40, "Icon-20@2x.png"),
    ("iphone", "20x20", "3x", 60, "Icon-20@3x.png"),
    ("iphone", "29x29", "2x", 58, "Icon-29@2x.png"),
    ("iphone", "29x29", "3x", 87, "Icon-29@3x.png"),
    ("iphone", "40x40", "2x", 80, "Icon-40@2x.png"),
    ("iphone", "40x40", "3x", 120, "Icon-40@3x.png"),
    ("iphone", "60x60", "2x", 120, "Icon-60@2x.png"),
    ("iphone", "60x60", "3x", 180, "Icon-60@3x.png"),
    ("ipad", "20x20", "1x", 20, "Icon-20.png"),
    ("ipad", "20x20", "2x", 40, "Icon-20@2x.png"),
    ("ipad", "29x29", "1x", 29, "Icon-29.png"),
    ("ipad", "29x29", "2x", 58, "Icon-29@2x.png"),
    ("ipad", "40x40", "1x", 40, "Icon-40.png"),
    ("ipad", "40x40", "2x", 80, "Icon-40@2x.png"),
    ("ipad", "76x76", "1x", 76, "Icon-76.png"),
    ("ipad", "76x76", "2x", 152, "Icon-76@2x.png"),
    ("ipad", "83.5x83.5", "2x", 167, "Icon-83.5@2x.png"),
    ("ios-marketing", "1024x1024", "1x", 1024, "Icon-1024.png"),
]


def draw_art(size_px):
    s = size_px / DP
    img = Image.new("RGB", (size_px, size_px), BG)
    d = ImageDraw.Draw(img)
    cx = cy = size_px / 2

    lw = max(1, round(1.2 * s))
    d.rectangle([0, cy - lw / 2, size_px, cy + lw / 2], fill=LINE)
    d.rectangle([cx - lw / 2, 0, cx + lw / 2, size_px], fill=LINE)

    off = STONE_OFFSET_DP * s
    r = STONE_R_DP * s
    stroke = max(1, round(1.1 * s))
    cells = [
        (-off, -off, BLACK_STONE),
        (off, -off, WHITE_STONE),
        (-off, off, WHITE_STONE),
        (off, off, BLACK_STONE),
    ]
    for dx, dy, fill in cells:
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                  fill=fill, outline=STROKE, width=stroke)
    return img


def find_appiconset(root):
    hits = glob.glob(os.path.join(root, "**", "AppIcon.appiconset"), recursive=True)
    if hits:
        return hits[0]
    return os.path.join(root, "Assets.xcassets", "AppIcon.appiconset")


def main(root):
    out = find_appiconset(root)
    os.makedirs(out, exist_ok=True)
    print("appiconset:", out)

    for px in SIZES:
        draw_art(px).save(os.path.join(out, "Icon-%d.png" % px), "PNG", optimize=True)

    images = []
    for idiom, size, scale, px, fname in ENTRIES:
        images.append({
            "filename": "Icon-%d.png" % px,
            "idiom": idiom,
            "scale": scale,
            "size": size,
        })
    contents = {"images": images, "info": {"author": "xcode", "version": 1}}
    with open(os.path.join(out, "Contents.json"), "w", encoding="utf-8") as f:
        json.dump(contents, f, indent=2, ensure_ascii=False)

    for f in os.listdir(out):
        if f.endswith(".png") and not f.startswith("Icon-"):
            os.remove(os.path.join(out, f))
            print("  removed stale", f)

    print("done:", len(SIZES), "png")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: gen_ios_icons.py <gen/apple dir>")
    main(sys.argv[1])
