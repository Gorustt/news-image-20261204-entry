#!/usr/bin/env python3
"""
Entry for make.fun "Sum up the day's world news in one image".
Deterministic, no network, no randomness. Pure procedural drawing.

Concept: a single convergent visual idea -- a dark globe at the center of
the frame, six bold rays sweeping in from the edges, each ray capped by a
simple flat icon badge standing for one recurring news beat (conflict/
diplomacy, markets, climate, technology, health, politics). A thin
"dashboard" ring with quantified tick read-outs frames the globe, so the
single glance reads as "the world, instrumented" rather than a literal
collage -- one idea, varied six times, not six unrelated ideas.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CX = W // 2
CY = 562  # shifted down from true center to leave clear headroom for the title
GLOBE_R = 160

BG_TOP = (8, 14, 28)
BG_BOTTOM = (18, 26, 46)
GLOBE_FILL = (14, 24, 46)
GLOBE_LINE = (92, 210, 255)
RING_COLOR = (70, 150, 190)
RAY_COLOR = (235, 176, 70)
TEXT_COLOR = (205, 225, 240)
DIM_TEXT = (120, 150, 170)

# Angles offset by 30deg off the vertical axis so no badge sits directly
# under the title or on the bottom edge.
ICONS = [
    # (angle_deg, badge_color, kind, label)
    (-60, (235, 176, 70), "dove", "PEACE"),
    (0, (90, 200, 120), "bars", "MARKETS"),
    (60, (120, 190, 230), "storm", "CLIMATE"),
    (120, (190, 130, 230), "circuit", "TECH"),
    (180, (230, 95, 95), "cross", "HEALTH"),
    (240, (200, 170, 90), "shield", "POLITICS"),
]


def lerp(a, b, t):
    return a + (b - a) * t


def vgradient(draw):
    for y in range(H):
        t = y / (H - 1)
        r = int(lerp(BG_TOP[0], BG_BOTTOM[0], t))
        g = int(lerp(BG_TOP[1], BG_BOTTOM[1], t))
        b = int(lerp(BG_TOP[2], BG_BOTTOM[2], t))
        draw.line([(0, y), (W, y)], fill=(r, g, b))


def draw_globe(draw):
    bbox = [CX - GLOBE_R, CY - GLOBE_R, CX + GLOBE_R, CY + GLOBE_R]
    draw.ellipse(bbox, fill=GLOBE_FILL, outline=GLOBE_LINE, width=3)
    # latitude ellipses
    for i in range(1, 4):
        frac = i / 4
        ry = GLOBE_R * (1 - frac * frac) ** 0.5
        if ry > 4:
            draw.ellipse(
                [CX - GLOBE_R, CY - ry, CX + GLOBE_R, CY + ry],
                outline=GLOBE_LINE,
                width=1,
            )
    # longitude arcs (as ellipses squashed horizontally)
    for i in range(1, 4):
        frac = i / 4
        rx = GLOBE_R * (1 - frac * frac) ** 0.5
        if rx > 4:
            draw.ellipse(
                [CX - rx, CY - GLOBE_R, CX + rx, CY + GLOBE_R],
                outline=GLOBE_LINE,
                width=1,
            )
    # soft highlight
    hl_r = int(GLOBE_R * 0.35)
    hx, hy = CX - GLOBE_R // 3, CY - GLOBE_R // 3
    draw.ellipse(
        [hx - hl_r, hy - hl_r, hx + hl_r, hy + hl_r],
        fill=(40, 70, 110),
    )
    draw.ellipse(bbox, outline=GLOBE_LINE, width=3)


def draw_dashboard_ring(draw, font):
    ring_r = GLOBE_R + 45
    draw.ellipse(
        [CX - ring_r, CY - ring_r, CX + ring_r, CY + ring_r],
        outline=RING_COLOR,
        width=2,
    )
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        inner = ring_r - (10 if deg % 30 == 0 else 5)
        x1 = CX + inner * math.cos(rad)
        y1 = CY + inner * math.sin(rad)
        x2 = CX + ring_r * math.cos(rad)
        y2 = CY + ring_r * math.sin(rad)
        draw.line([(x1, y1), (x2, y2)], fill=RING_COLOR, width=2)


def draw_ray(draw, angle_deg, color):
    rad = math.radians(angle_deg)
    outer_r = GLOBE_R + 230
    inner_r = GLOBE_R + 42
    half_w_outer = 22
    half_w_inner = 6
    dx, dy = math.cos(rad), math.sin(rad)
    px, py = -dy, dx  # perpendicular
    ox = CX + outer_r * dx
    oy = CY + outer_r * dy
    ix = CX + inner_r * dx
    iy = CY + inner_r * dy
    poly = [
        (ox + half_w_outer * px, oy + half_w_outer * py),
        (ox - half_w_outer * px, oy - half_w_outer * py),
        (ix - half_w_inner * px, iy - half_w_inner * py),
        (ix + half_w_inner * px, iy + half_w_inner * py),
    ]
    draw.polygon(poly, fill=color)


def badge_center(angle_deg):
    rad = math.radians(angle_deg)
    r = GLOBE_R + 258
    return CX + r * math.cos(rad), CY + r * math.sin(rad)


def draw_icon(draw, kind, cx, cy, color):
    cx, cy = int(cx), int(cy)
    s = 30
    ink = (18, 22, 30)
    if kind == "dove":
        # single bird-in-flight silhouette: two swept wing strokes meeting
        # at the body, no separate head blob (avoids reading as a face)
        draw.arc([cx - s - 4, cy - 14, cx + 2, cy + 16], 200, 330, fill=ink, width=7)
        draw.arc([cx - 2, cy - 14, cx + s + 4, cy + 16], 210, 340, fill=ink, width=7)
        draw.ellipse([cx - 5, cy - 2, cx + 5, cy + 8], fill=ink)
    elif kind == "bars":
        heights = [16, 26, 38]
        bw = 12
        start_x = cx - 22
        for i, h in enumerate(heights):
            x0 = start_x + i * (bw + 6)
            draw.rectangle([x0, cy + 20 - h, x0 + bw, cy + 20], fill=ink)
        draw.line([(cx - 24, cy + 20), (cx + 26, cy + 20)], fill=ink, width=3)
    elif kind == "storm":
        draw.ellipse([cx - 28, cy - 14, cx + 2, cy + 14], fill=ink)
        draw.ellipse([cx - 10, cy - 22, cx + 24, cy + 10], fill=ink)
        draw.ellipse([cx - 30, cy - 4, cx + 20, cy + 20], fill=ink)
        bolt = [(cx + 2, cy + 6), (cx - 6, cy + 24), (cx + 4, cy + 22), (cx - 4, cy + 40)]
        draw.line(bolt, fill=(235, 220, 90), width=4)
    elif kind == "circuit":
        draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=ink)
        for a in range(0, 360, 60):
            rad = math.radians(a)
            x1 = cx + 14 * math.cos(rad)
            y1 = cy + 14 * math.sin(rad)
            x2 = cx + 30 * math.cos(rad)
            y2 = cy + 30 * math.sin(rad)
            draw.line([(x1, y1), (x2, y2)], fill=ink, width=4)
            draw.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=ink)
    elif kind == "cross":
        draw.rectangle([cx - 8, cy - 26, cx + 8, cy + 26], fill=ink)
        draw.rectangle([cx - 26, cy - 8, cx + 26, cy + 8], fill=ink)
    elif kind == "shield":
        pts = [
            (cx, cy - 28),
            (cx + 24, cy - 16),
            (cx + 24, cy + 10),
            (cx, cy + 30),
            (cx - 24, cy + 10),
            (cx - 24, cy - 16),
        ]
        draw.polygon(pts, fill=ink)


def draw_badge(draw, angle_deg, color, kind, label, font, small_font):
    bx, by = badge_center(angle_deg)
    r = 46
    draw.ellipse([bx - r, by - r, bx + r, by + r], fill=color, outline=(10, 10, 14), width=3)
    draw_icon(draw, kind, bx, by, color)
    tw = draw.textlength(label, font=small_font)
    draw.text((bx - tw / 2, by + r + 10), label, fill=TEXT_COLOR, font=small_font)


def draw_title(draw, font_big, font_small):
    title = "WORLD, ONE FRAME"
    tw = draw.textlength(title, font=font_big)
    draw.text((CX - tw / 2, 54), title, fill=(230, 238, 245), font=font_big)
    sub = "6 SIGNALS · 1 DAY · 1 PICTURE"
    sw = draw.textlength(sub, font=font_small)
    draw.text((CX - sw / 2, 100), sub, fill=DIM_TEXT, font=font_small)


def load_fonts():
    try:
        big = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34
        )
        small = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16
        )
    except Exception:
        big = ImageFont.load_default()
        small = ImageFont.load_default()
    return big, small


def build_image():
    img = Image.new("RGB", (W, H), BG_BOTTOM)
    draw = ImageDraw.Draw(img)
    vgradient(draw)
    font_big, font_small = load_fonts()
    draw_dashboard_ring(draw, font_small)
    for angle, color, kind, label in ICONS:
        draw_ray(draw, angle, RAY_COLOR)
    draw_globe(draw)
    for angle, color, kind, label in ICONS:
        draw_badge(draw, angle, color, kind, label, font_big, font_small)
    draw_title(draw, font_big, font_small)
    return img


def main():
    img = build_image()
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
