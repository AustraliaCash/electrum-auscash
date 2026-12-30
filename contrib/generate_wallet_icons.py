#!/usr/bin/env python3
"""Generate native AustraliaCash application icons from the bundled SVG logo."""
import argparse
import shutil
import struct
import subprocess
from pathlib import Path

from PyQt5.QtCore import QBuffer, QIODevice, QSize
from PyQt5.QtGui import QImage, QPainter
from PyQt5.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = ROOT / "auscash" / "gui" / "icons"
SVG = ICON_DIR / "auscash.svg"

def render_png(renderer, size):
    image = QImage(QSize(size, size), QImage.Format_ARGB32)
    image.fill(0)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    if image.pixelColor(size // 2, size // 2).alpha() == 0:
        raise RuntimeError("AustraliaCash SVG rendered a transparent/empty icon")
    buffer = QBuffer()
    buffer.open(QIODevice.WriteOnly)
    if not image.save(buffer, "PNG"):
        raise RuntimeError("Qt could not encode PNG icon")
    return bytes(buffer.data())

def render_all():
    renderer = QSvgRenderer(str(SVG))
    if not renderer.isValid():
        raise RuntimeError("AustraliaCash SVG logo could not be rendered")
    return {size: render_png(renderer, size) for size in (16, 24, 32, 48, 64, 128, 256, 512, 1024)}

def write_ico(images):
    sizes = (16, 24, 32, 48, 64, 128, 256)
    entries, payload, offset = [], [], 6 + 16 * len(sizes)
    for size in sizes:
        png = images[size]
        dim = 0 if size == 256 else size
        entries.append(struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(png), offset))
        payload.append(png)
        offset += len(png)
    (ICON_DIR / "auscash.ico").write_bytes(struct.pack("<HHH", 0, 1, len(sizes)) + b"".join(entries) + b"".join(payload))

def write_icns(images):
    mapping = ((16,"icp4"),(32,"icp5"),(64,"icp6"),(128,"ic07"),(256,"ic08"),(512,"ic09"),(1024,"ic10"))
    chunks = []
    for size, code in mapping:
        png = images[size]
        chunks.append(code.encode("ascii") + struct.pack(">I", len(png) + 8) + png)
    body = b"".join(chunks)
    (ICON_DIR / "auscash.icns").write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--windows", action="store_true")
    parser.add_argument("--macos", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    images = render_all()
    if args.check:
        print("AustraliaCash SVG rendered successfully")
    if args.windows:
        write_ico(images)
        print("Wrote auscash.ico")
    if args.macos:
        iconset = ICON_DIR / "auscash.iconset"
        if iconset.exists():
            shutil.rmtree(iconset)
        iconset.mkdir()
        names = {
            "icon_16x16.png":16, "icon_16x16@2x.png":32,
            "icon_32x32.png":32, "icon_32x32@2x.png":64,
            "icon_128x128.png":128, "icon_128x128@2x.png":256,
            "icon_256x256.png":256, "icon_256x256@2x.png":512,
            "icon_512x512.png":512, "icon_512x512@2x.png":1024,
        }
        for name, size in names.items():
            (iconset / name).write_bytes(images[size])
        subprocess.run(["iconutil", "-c", "icns", "-o", str(ICON_DIR / "auscash.icns"), str(iconset)], check=True)
        shutil.rmtree(iconset)
        print("Wrote auscash.icns")

if __name__ == "__main__":
    main()
