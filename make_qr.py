#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据页面地址生成高分辨率二维码 PNG，可选生成带标题的分享卡片。

用法：python3 make_qr.py "https://xxx.github.io/repo/" [输出目录] [--card]
"""
import os
import sys

import qrcode
from qrcode.constants import ERROR_CORRECT_H

# 卡片配色，与页面主色保持一致
BG = (247, 243, 235)
INK = (44, 30, 24)
ACCENT = (142, 62, 47)

CJK_FONT_CANDIDATES = (
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
)


def _font(size: int):
    """加载可显示中文的字体，找不到就退化为 Pillow 默认字体。"""
    from PIL import ImageFont

    for path in CJK_FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def build_qr(url: str, out_path: str) -> str:
    qr = qrcode.QRCode(
        version=None,               # 自动选择最小可容纳版本
        error_correction=ERROR_CORRECT_H,  # 高容错，打印/远距离扫码更稳
        box_size=16,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#2C1E18", back_color="#FFFFFF")
    img.save(out_path)
    return out_path


def build_card(qr_path: str, url: str, out_path: str, title: str = "古道骏茶") -> str:
    """把二维码放进一张带标题的分享卡片里，方便直接发给别人扫。"""
    from PIL import Image, ImageDraw

    qr_img = Image.open(qr_path).convert("RGB")
    qr_size = 660
    qr_img = qr_img.resize((qr_size, qr_size), Image.NEAREST)

    width = qr_size + 120
    height = qr_size + 300
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)

    title_font = _font(40)
    sub_font = _font(24)
    url_font = _font(22)

    # 顶部标题（居中）
    draw.text((width / 2, 52), title, font=title_font, fill=INK, anchor="mm")
    draw.text((width / 2, 100), "茶马古道文创 DIY 迷你普洱茶砖", font=sub_font, fill=ACCENT, anchor="mm")

    # 二维码白底卡片（略大一圈留白，保证扫码静区）
    pad = 24
    top = 140
    draw.rounded_rectangle(
        (60 - pad, top, 60 + qr_size + pad, top + qr_size + pad),
        radius=18,
        fill=(255, 255, 255),
        outline=(229, 222, 201),
        width=2,
    )
    canvas.paste(qr_img, (60, top))

    # 底部地址
    draw.text((width / 2, height - 56), url, font=url_font, fill=(110, 96, 88), anchor="mm")

    canvas.save(out_path)
    return out_path


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--card"]
    want_card = "--card" in sys.argv

    if not args:
        print("用法：python3 make_qr.py <URL> [输出目录] [--card]")
        raise SystemExit(1)

    url = args[0].strip()
    out_dir = args[1] if len(args) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)

    name = "qr_" + "".join(c if c.isalnum() else "_" for c in url.replace("https://", "")).strip("_")[:60] + ".png"
    path = build_qr(url, os.path.join(out_dir, name))
    print("二维码已生成：", path, os.path.getsize(path), "bytes")

    if want_card:
        card = build_card(path, url, os.path.join(out_dir, "qr_card.png"))
        print("分享卡片已生成：", card, os.path.getsize(card), "bytes")


if __name__ == "__main__":
    main()
