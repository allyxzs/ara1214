#!/usr/bin/env python3
"""Generate print.png and demo.gif (PIL only, offline, deterministic).

Draws a faithful miniature of the web UI (dark purple, scenario cards,
inventory/demand curve) using the real demo numbers from the core.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from stock_simulator.core import analyze, demo_scenarios  # noqa: E402

ACCENT = "#c084fc"
ACCENT2 = "#e879f9"
AMBER = "#fbbf24"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    p = "/usr/share/fonts/truetype/dejavu/" + name
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


SUMMARY = analyze(demo_scenarios())
REC = next(r for r in SUMMARY["scenarios"]
           if r["name"] == SUMMARY["recommended"])


def frame(t=1.0):
    """t in 0..1: how much of the curve is drawn (for the gif)."""
    W, H = 1200, 750
    img = Image.new("RGB", (W, H), (20, 8, 38))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        d.line([(0, y), (W, y)],
               fill=(int(20 + 14 * y / H), int(8 + 6 * y / H),
                     int(38 + 22 * y / H)))
    d.ellipse([-200, -240, 420, 320], fill=hx("#7c3aed") + (70,))
    d.ellipse([840, 430, 1380, 920], fill=hx("#a21caf") + (55,))
    # header pills
    d.rounded_rectangle([48, 34, 470, 90], 28, fill=(255, 255, 255, 20),
                        outline=(255, 255, 255, 50))
    d.text((72, 48), "ARA 1214 · Stock Simulator", font=font(25, True),
           fill=(243, 234, 255))
    for i, lab in enumerate(["EN", "PT", "ES"]):
        x = 930 + i * 72
        d.rounded_rectangle([x, 34, x + 60, 90], 28,
                            fill=hx(ACCENT) if i == 0 else (255, 255, 255, 22))
        d.text((x + 15, 50), lab, font=font(20, True),
               fill=(42, 10, 69) if i == 0 else (233, 213, 255))
    d.text((52, 112), "Inventory and demand curve", font=font(34, True),
           fill=(243, 234, 255))
    d.text((52, 156),
           f"Recommended: {REC['name']} · total {REC['totalCost']:.2f} · "
           f"service {REC['serviceLevel'] * 100:.1f}%",
           font=font(22), fill=(214, 194, 242))
    # hero curve panel
    x0, y0, x1, y1 = 48, 205, 760, 545
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=(255, 255, 255, 16),
                        outline=(255, 255, 255, 55), width=2)
    daily = REC["daily"]
    n = len(daily)
    shown = max(2, int(round(n * t)))
    ms = max(r["onHand"] for r in daily) or 1
    md = max(r["demand"] for r in daily) or 1
    px0, py0, px1, py1 = x0 + 56, y0 + 34, x1 - 30, y1 - 44
    for k in range(5):
        gy = py0 + (py1 - py0) * k / 4
        d.line([(px0, gy), (px1, gy)], fill=(255, 255, 255, 30))
        d.text((x0 + 12, gy - 10), str(round(ms * (1 - k / 4))),
               font=font(16), fill=(203, 184, 232))
    def sx(i):
        return px0 + (px1 - px0) * i / (n - 1)

    def sy(v, m):
        return py0 + (py1 - py0) * (1 - v / m)

    stock = [(sx(i), sy(daily[i]["onHand"], ms)) for i in range(shown)]
    d.polygon([(px0, py1)] + stock + [(stock[-1][0], py1)],
              fill=hx(ACCENT) + (60,))
    d.line(stock, fill=hx(ACCENT), width=5, joint="curve")
    dem = [(sx(i), sy(daily[i]["demand"], md)) for i in range(shown)]
    for a, b in zip(dem, dem[1:]):
        d.line([a, b], fill=hx(AMBER), width=3)
    d.ellipse([stock[-1][0] - 8, stock[-1][1] - 8,
               stock[-1][0] + 8, stock[-1][1] + 8], fill=hx(ACCENT2))
    d.text((px0, y1 - 34), "day 1", font=font(16), fill=(203, 184, 232))
    d.text((px1 - 52, y1 - 34), f"day {n}", font=font(16),
           fill=(203, 184, 232))
    # scenario cards (right column)
    cx0, cx1 = 788, 1152
    for i, r in enumerate(SUMMARY["scenarios"]):
        cy0 = 205 + i * 88
        sel = r["name"] == SUMMARY["recommended"]
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 76], 20,
                            fill=(255, 255, 255, 22 if sel else 13),
                            outline=hx(ACCENT) + (255,) if sel
                            else (255, 255, 255, 45),
                            width=3 if sel else 1)
        d.text((cx0 + 18, cy0 + 10), r["name"], font=font(21, True),
               fill=(243, 234, 255))
        if sel:
            d.rounded_rectangle([cx1 - 150, cy0 + 10, cx1 - 14, cy0 + 38],
                                14, fill=hx(ACCENT))
            d.text((cx1 - 138, cy0 + 14), "recommended", font=font(15, True),
                   fill=(42, 10, 69))
        d.text((cx0 + 18, cy0 + 40),
               f"{r['totalCost']:.2f} · {r['serviceLevel'] * 100:.1f}% · "
               f"{r['orders']} orders",
               font=font(19), fill=(214, 194, 242))
    # bottom strip: cost breakdown of recommended
    d.rounded_rectangle([48, 572, 1152, 702], 26, fill=(255, 255, 255, 14),
                        outline=(255, 255, 255, 45), width=2)
    parts = [("Holding", REC["holdingCost"], ACCENT),
             ("Ordering", REC["orderingCost"], ACCENT2),
             ("Stockout", REC["stockoutCost"], AMBER)]
    d.text((76, 592), f"{REC['name']} cost breakdown (30 days)",
           font=font(22, True), fill=(243, 234, 255))
    bx, bw = 76, 1048
    total = max(REC["totalCost"], 1)
    for label, val, col in parts:
        wseg = bw * val / total
        if wseg > 2:
            d.rounded_rectangle([bx, 634, bx + wseg, 666], 10, fill=hx(col))
        bx += wseg
    lx = 76
    for label, val, col in parts:
        d.text((lx, 672), f"{label} {val:.2f}", font=font(18),
               fill=(233, 213, 255))
        lx += 300
    return img


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    frame(1.0).save(os.path.join(ROOT, "assets", "print.png"))
    frames = [frame((i + 1) / 12) for i in range(12)]
    frames += [frame(1.0)] * 4
    frames[0].save(os.path.join(ROOT, "assets", "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=140, loop=0)
    print("wrote assets/print.png assets/demo.gif")


if __name__ == "__main__":
    main()
