#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据页面地址生成高分辨率二维码 PNG。

用法：python3 make_qr.py "https://xxx.github.io/repo/" [输出目录]
"""
import os
import sys

import qrcode
from qrcode.constants import ERROR_CORRECT_H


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


def main() -> None:
    if len(sys.argv) < 2:
        print("用法：python3 make_qr.py <URL> [输出目录]")
        raise SystemExit(1)

    url = sys.argv[1].strip()
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)

    name = "qr_" + "".join(c if c.isalnum() else "_" for c in url.replace("https://", "")).strip("_")[:60] + ".png"
    path = build_qr(url, os.path.join(out_dir, name))
    print("二维码已生成：", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
