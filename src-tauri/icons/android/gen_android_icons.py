#!/usr/bin/env python3
"""生成 Android 启动图标（棋盘 + 黑白双子），写入 gen/android res 目录。

用法（在 android init 之后执行）：
    python3 src-tauri/icons/android/gen_android_icons.py src-tauri/gen/android/app/src/main/res

依赖：Pillow（CI 里 pip install pillow）。
"""
import os
import sys
from PIL import Image, ImageDraw

BG = (243, 206, 62, 255)      # 棋盘黄
LINE = (45, 38, 22, 255)      # 网格线
BLACK_STONE = (28, 28, 28, 255)
WHITE_STONE = (250, 250, 248, 255)
STROKE = (20, 20, 20, 255)

# 108dp 画布；自适应图标可见区域只有中间 72dp 圆（半径 36dp）
DP = 108
STONE_OFFSET_DP = 16.0
STONE_R_DP = 12.8


def draw_art(size_px, full_bleed=False, transparent_bg=False):
    """按 108dp 画布绘制图形，返回 RGBA 图。full_bleed=True 时网格铺满画布。"""
    s = size_px / DP
    img = Image.new("RGBA", (size_px, size_px), (0, 0, 0, 0) if transparent_bg else BG)
    d = ImageDraw.Draw(img)
    cx = cy = size_px / 2

    lw = max(1, round(1.2 * s))
    if full_bleed:
        d.rectangle([0, cy - lw / 2, size_px, cy + lw / 2], fill=LINE)
        d.rectangle([cx - lw / 2, 0, cx + lw / 2, size_px], fill=LINE)
    else:
        half = 36 * s
        d.rectangle([cx - half, cy - lw / 2, cx + half, cy + lw / 2], fill=LINE)
        d.rectangle([cx - lw / 2, cy - half, cx + lw / 2, cy + half], fill=LINE)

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


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "PNG", optimize=True)
    print("  ->", path, img.size)


def main(res_dir):
    # 传统图标（API 25 及以下直接使用位图）
    legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for dpi, px in legacy.items():
        art = draw_art(px, full_bleed=True)
        save(art, os.path.join(res_dir, f"mipmap-{dpi}", "ic_launcher.png"))
        mask = Image.new("L", (px, px), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, px - 1, px - 1], fill=255)
        round_art = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        round_art.paste(art, (0, 0), mask)
        save(round_art, os.path.join(res_dir, f"mipmap-{dpi}", "ic_launcher_round.png"))

    # 自适应图标前景层：108dp 画布，只画图形，背景交给纯色
    fg = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
    for dpi, px in fg.items():
        save(draw_art(px, transparent_bg=True),
             os.path.join(res_dir, f"mipmap-{dpi}", "ic_launcher_foreground.png"))

    # 背景色资源
    values = os.path.join(res_dir, "values", "ic_launcher_background.xml")
    os.makedirs(os.path.dirname(values), exist_ok=True)
    with open(values, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
                '    <color name="ic_launcher_background">#F3CE3E</color>\n</resources>\n')
    print("  ->", values)

    # 自适应图标描述（API 26+）
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n'
           '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
           '    <background android:drawable="@color/ic_launcher_background" />\n'
           '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
           '</adaptive-icon>\n')
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        p = os.path.join(res_dir, "mipmap-anydpi-v26", name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(xml)
        print("  ->", p)

    # 注意：不要删 tauri 模板自带的 drawable/ic_launcher_background.png，
    # 我们只是不再引用它，留着不影响构建。


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: gen_android_icons.py <res_dir>")
    main(sys.argv[1])
