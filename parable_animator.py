#!/usr/bin/env python3
"""
2.5D STYLIZED PARABLE ANIMATION ENGINE (1080x1920, 30 FPS)
Children's-book meets Pixar-lite look with warm golden-hour lighting:
- Round beige heads, tiny blinking dot eyes, expressive eyebrows, thin stick limbs
- Consistent cast: Poor man (flat cap + patched brown coat), Rich man (monocle +
  green coat + yellow vest + round belly), Woman (black bun + green dress),
  Chickens (white & orange hens with red comb)
- Animated story props (seeds, sprouts, orchard, bucket, leaking bucket, barrels,
  gold coins, fish, bridge, clock, donkey sacks)
- Cinematic camera motion per scene: slow push-in, pan, top-down + dust motes
- Big bold white word-by-word captions with heavy black outline
"""

import math
import os
import random
import subprocess
from typing import List, Optional, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "parables")

OUTLINE = (42, 28, 20)
SKIN = (232, 198, 164)
SKIN_SHADOW = (207, 168, 134)
SKIN_HIGHLIGHT = (247, 224, 196)


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * _clamp(t, 0.0, 1.0)


def _ease_in_out(t: float) -> float:
    t = _clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _draw_jointed_limb(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    width: int = 11,
    color: Tuple[int, int, int] = OUTLINE,
):
    pts = [p0, p1, p2]
    draw.line(pts, fill=color, width=width, joint="curve")
    r = width // 2
    for px, py in pts:
        draw.ellipse([px - r, py - r, px + r, py + r], fill=color)


def _draw_stylized_head(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    mood: str,
    blink_amount: float,
    talk_open: float,
    facing: int = 1,
    accessory: str = "",
):
    """Draws the iconic round beige head with 2.5D shading, tiny dot eyes, expressive brows."""
    # Base head circle
    x0, y0, x1, y1 = cx - radius, cy - radius, cx + radius, cy + radius
    draw.ellipse([x0, y0, x1, y1], fill=SKIN, outline=OUTLINE, width=5)

    # Soft 2.5D shading crescent & golden rim highlight
    draw.arc([x0 + 6, y0 + 6, x1 - 6, y1 - 6], start=105, end=235, fill=SKIN_SHADOW, width=10)
    draw.arc([x0 + 6, y0 + 6, x1 - 6, y1 - 6], start=295, end=35, fill=SKIN_HIGHLIGHT, width=6)

    # Rosy warm cheek blush
    cheek_r = radius * 0.16
    cheek_y = cy + radius * 0.16
    draw.ellipse([cx - radius * 0.56 - cheek_r, cheek_y - cheek_r * 0.65,
                  cx - radius * 0.56 + cheek_r, cheek_y + cheek_r * 0.65], fill=(224, 152, 126))
    draw.ellipse([cx + radius * 0.56 - cheek_r, cheek_y - cheek_r * 0.65,
                  cx + radius * 0.56 + cheek_r, cheek_y + cheek_r * 0.65], fill=(224, 152, 126))

    # Eyes (shifted slightly toward facing direction for 2.5D turn)
    look_x = facing * radius * 0.10
    eye_dx = radius * 0.30
    eye_y = cy - radius * 0.05
    eye_r = max(5, int(radius * 0.095))

    for side in (-1, 1):
        ex = cx + look_x + side * eye_dx
        if blink_amount > 0.4:
            draw.line([(ex - eye_r - 2, eye_y), (ex + eye_r + 2, eye_y)], fill=OUTLINE, width=4)
        else:
            draw.ellipse([ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r], fill=OUTLINE)
            # Tiny golden catchlight
            draw.ellipse([ex - 2, eye_y - eye_r + 2, ex + 2, eye_y - eye_r + 6], fill=(255, 245, 220))

    # Monocle for Rich man
    if accessory == "MONOCLE":
        mx = cx + look_x + eye_dx
        mr = radius * 0.24
        draw.ellipse([mx - mr, eye_y - mr, mx + mr, eye_y + mr], outline=(235, 190, 62), width=5)
        draw.arc([mx - mr + 4, eye_y - mr + 4, mx + mr - 4, eye_y + mr - 4], start=210, end=270, fill=(255, 248, 210), width=3)
        # Hanging chain
        draw.line([(mx + mr - 2, eye_y + 4), (mx + mr + 8, cy + radius * 0.85)], fill=(215, 168, 52), width=3)

    # Expressive floating eyebrows
    brow_y = eye_y - radius * 0.28
    brow_w = radius * 0.21
    for side in (-1, 1):
        bx = cx + look_x + side * eye_dx
        if mood == "tension":
            # Furrowed worried/intense angle (outer down or inner pinched)
            dy = -6 * side
            draw.line([(bx - brow_w, brow_y - dy), (bx + brow_w, brow_y + dy)], fill=OUTLINE, width=5)
        elif mood == "triumph":
            # Raised cheerful arches
            draw.arc([bx - brow_w, brow_y - 12, bx + brow_w, brow_y + 8], start=190, end=350, fill=OUTLINE, width=5)
        elif mood == "wise":
            # Gentle thoughtful arched brows
            draw.arc([bx - brow_w, brow_y - 10, bx + brow_w, brow_y + 6], start=195, end=345, fill=OUTLINE, width=5)
        else:
            draw.arc([bx - brow_w, brow_y - 8, bx + brow_w, brow_y + 8], start=200, end=340, fill=OUTLINE, width=5)

    # Minimal expressive mouth synced to speech
    my = cy + radius * 0.36
    mw = radius * 0.24
    if talk_open > 0.28:
        mh = radius * (0.08 + 0.14 * talk_open)
        draw.ellipse([cx + look_x - mw * 0.7, my - mh * 0.6, cx + look_x + mw * 0.7, my + mh], fill=(128, 56, 48), outline=OUTLINE, width=4)
    elif mood == "tension":
        draw.arc([cx + look_x - mw, my - 4, cx + look_x + mw, my + 18], start=200, end=340, fill=OUTLINE, width=4)
    elif mood in ("triumph", "wise"):
        draw.arc([cx + look_x - mw, my - 12, cx + look_x + mw, my + 12], start=15, end=165, fill=OUTLINE, width=4)
    else:
        draw.line([(cx + look_x - mw * 0.7, my), (cx + look_x + mw * 0.7, my - 2)], fill=OUTLINE, width=4)

    # Hats / Hair accessories
    if accessory == "CAP":
        # Flat brown cap
        cap_y = cy - radius * 0.52
        draw.chord([cx - radius * 0.98, cy - radius * 1.16, cx + radius * 0.98, cap_y + 22], start=175, end=365, fill=(116, 78, 52), outline=OUTLINE, width=5)
        # Visor brim pointing in facing direction
        brim_x0 = cx - radius * 0.3 if facing > 0 else cx - radius * 1.15
        brim_x1 = cx + radius * 1.15 if facing > 0 else cx + radius * 0.3
        draw.rounded_rectangle([brim_x0, cap_y - 2, brim_x1, cap_y + 14], radius=7, fill=(92, 60, 38), outline=OUTLINE, width=4)
    elif accessory == "BUN":
        # Woman's black hair bun + neat hair cap
        hair_c = (38, 30, 28)
        draw.chord([cx - radius * 0.98, cy - radius * 1.05, cx + radius * 0.98, cy - radius * 0.18], start=180, end=360, fill=hair_c, outline=OUTLINE, width=4)
        bun_r = radius * 0.36
        bun_x = cx - facing * radius * 0.55
        bun_y = cy - radius * 0.95
        draw.ellipse([bun_x - bun_r, bun_y - bun_r, bun_x + bun_r, bun_y + bun_r], fill=hair_c, outline=OUTLINE, width=4)


def draw_character(
    draw: ImageDraw.ImageDraw,
    role: str,
    x: float,
    ground_y: float,
    scale: float,
    t: float,
    mood: str,
    pose: str = "talk",
    facing: int = 1,
    seed_offset: float = 0.0,
):
    """
    Renders animated 2.5D character anchored at (x, ground_y).
    Supports: 'Poor man', 'Rich man', 'Woman', 'Chickens'.
    """
    if role == "Chickens":
        _draw_chickens(draw, x, ground_y, scale, t, facing)
        return

    # Timing parameters for continuous natural animation
    blink_cycle = (t + seed_offset) % 2.9
    blink_amount = 1.0 if 2.68 <= blink_cycle <= 2.84 else 0.0
    bob = math.sin(t * 4.2 + seed_offset) * 5.0 * scale
    talk_open = abs(math.sin(t * 9.5 + seed_offset)) * (0.75 if pose == "talk" else 0.15)
    walk_swing = math.sin(t * 7.5 + seed_offset) if pose == "walk" else 0.0

    # Ground contact shadow
    sh_w = (76 if role == "Rich man" else 62) * scale
    sh_h = 16 * scale
    draw.ellipse([x - sh_w, ground_y - sh_h, x + sh_w, ground_y + sh_h], fill=(35, 24, 16, 110))

    # Vertical anatomy anchored to ground_y
    leg_h = 128 * scale
    torso_h = 148 * scale
    head_r = 68 * scale

    hip_y = ground_y - leg_h + bob * 0.4
    shoulder_y = hip_y - torso_h + 24 * scale
    head_cy = hip_y - torso_h - head_r * 0.78 + bob

    # 1. Stick Legs
    stride = walk_swing * 28 * scale
    foot_lift_l = max(0.0, -walk_swing) * 14 * scale
    foot_lift_r = max(0.0, walk_swing) * 14 * scale
    hip_dx = (26 if role == "Rich man" else 20) * scale

    _draw_jointed_limb(
        draw,
        (x - hip_dx, hip_y - 6 * scale),
        (x - hip_dx - stride * 0.4, hip_y + leg_h * 0.52),
        (x - hip_dx - stride, ground_y - foot_lift_l),
        width=max(7, int(11 * scale)),
    )
    _draw_jointed_limb(
        draw,
        (x + hip_dx, hip_y - 6 * scale),
        (x + hip_dx + stride * 0.4, hip_y + leg_h * 0.52),
        (x + hip_dx + stride, ground_y - foot_lift_r),
        width=max(7, int(11 * scale)),
    )
    # Boots
    boot_w, boot_h = 18 * scale, 10 * scale
    for bx, by in [(x - hip_dx - stride, ground_y - foot_lift_l), (x + hip_dx + stride, ground_y - foot_lift_r)]:
        draw.ellipse([bx - boot_w * 0.6, by - boot_h, bx + boot_w * 1.1 * facing if facing > 0 else bx + boot_w * 0.6, by + boot_h * 0.5], fill=OUTLINE)

    # 2. Torso with exact character costume + 2.5D sunlit rim shading
    if role == "Rich man":
        # Wide round belly + green coat + yellow vest
        tw = 74 * scale
        draw.ellipse([x - tw, shoulder_y - 14 * scale, x + tw, hip_y + 18 * scale], fill=(54, 96, 62), outline=OUTLINE, width=5)
        # Coat 2.5D highlight + shadow
        draw.arc([x - tw + 6, shoulder_y - 8 * scale, x + tw - 6, hip_y + 12 * scale], start=280, end=40, fill=(84, 134, 88), width=6)
        draw.arc([x - tw + 6, shoulder_y - 8 * scale, x + tw - 6, hip_y + 12 * scale], start=110, end=230, fill=(38, 70, 44), width=8)
        # Yellow vest front
        vw = 44 * scale
        draw.ellipse([x - vw, shoulder_y - 8 * scale, x + vw, hip_y + 12 * scale], fill=(217, 167, 54), outline=OUTLINE, width=4)
        draw.arc([x - vw + 5, shoulder_y - 2 * scale, x + vw - 5, hip_y + 6 * scale], start=285, end=35, fill=(244, 206, 98), width=4)
        # Brass vest buttons
        for bi in range(3):
            by = shoulder_y + (28 + bi * 32) * scale
            draw.ellipse([x - 5 * scale, by - 5 * scale, x + 5 * scale, by + 5 * scale], fill=(246, 214, 96), outline=OUTLINE, width=2)
        accessory = "MONOCLE"
        arm_anchor_x = tw * 0.85

    elif role == "Woman":
        # Black hair bun, green dress
        tw_top = 40 * scale
        tw_bot = 68 * scale
        draw.polygon(
            [
                (x - tw_top, shoulder_y - 10 * scale),
                (x + tw_top, shoulder_y - 10 * scale),
                (x + tw_bot, hip_y + 26 * scale),
                (x - tw_bot, hip_y + 26 * scale),
            ],
            fill=(70, 118, 76),
            outline=OUTLINE,
            width=5,
        )
        # Golden rim edge on dress
        draw.line([(x + tw_top - 4, shoulder_y - 4 * scale), (x + tw_bot - 5, hip_y + 20 * scale)], fill=(104, 156, 104), width=5)
        # Subtle warm cream apron accent
        draw.polygon(
            [
                (x - 24 * scale, shoulder_y + 38 * scale),
                (x + 24 * scale, shoulder_y + 38 * scale),
                (x + 36 * scale, hip_y + 24 * scale),
                (x - 36 * scale, hip_y + 24 * scale),
            ],
            fill=(232, 216, 186),
            outline=OUTLINE,
            width=3,
        )
        accessory = "BUN"
        arm_anchor_x = tw_top * 0.9

    else:
        # Poor man: thin brown coat with stitched patch on chest + flat brown cap
        tw = 44 * scale
        draw.rounded_rectangle(
            [x - tw, shoulder_y - 12 * scale, x + tw, hip_y + 12 * scale],
            radius=int(24 * scale),
            fill=(124, 82, 54),
            outline=OUTLINE,
            width=5,
        )
        # 2.5D shadow & warm sunlit edge
        draw.line([(x - tw + 6, shoulder_y + 8 * scale), (x - tw + 6, hip_y - 8 * scale)], fill=(96, 62, 40), width=7)
        draw.line([(x + tw - 6, shoulder_y + 8 * scale), (x + tw - 6, hip_y - 8 * scale)], fill=(162, 114, 78), width=5)
        # Stitched patch on chest
        px0, py0 = x + 6 * scale, shoulder_y + 26 * scale
        pw, ph = 26 * scale, 28 * scale
        draw.rectangle([px0, py0, px0 + pw, py0 + ph], fill=(182, 142, 98), outline=OUTLINE, width=3)
        draw.line([(px0 - 4 * scale, py0 + 8 * scale), (px0 + 5 * scale, py0 + 8 * scale)], fill=OUTLINE, width=2)
        draw.line([(px0 + pw - 5 * scale, py0 + ph - 8 * scale), (px0 + pw + 4 * scale, py0 + ph - 8 * scale)], fill=OUTLINE, width=2)
        accessory = "CAP"
        arm_anchor_x = tw * 0.92

    # 3. Thin Stick Arms (gesturing / pointing / holding)
    gesture = math.sin(t * 5.2 + seed_offset) * 18 * scale
    arm_w = max(6, int(10 * scale))

    # Back arm
    back_sx = x - facing * arm_anchor_x
    _draw_jointed_limb(
        draw,
        (back_sx, shoulder_y + 10 * scale),
        (back_sx - facing * 28 * scale, shoulder_y + 62 * scale),
        (back_sx - facing * 14 * scale + walk_swing * 16 * scale, shoulder_y + 108 * scale),
        width=arm_w,
    )
    # Front gesturing arm
    front_sx = x + facing * arm_anchor_x
    if mood == "tension":
        # Raised hand near face/chest
        _draw_jointed_limb(
            draw,
            (front_sx, shoulder_y + 10 * scale),
            (front_sx + facing * 46 * scale, shoulder_y + 20 * scale),
            (front_sx + facing * 34 * scale, shoulder_y - 26 * scale + gesture * 0.4),
            width=arm_w,
        )
    elif pose in ("point", "talk"):
        _draw_jointed_limb(
            draw,
            (front_sx, shoulder_y + 10 * scale),
            (front_sx + facing * 42 * scale, shoulder_y + 42 * scale),
            (front_sx + facing * 74 * scale, shoulder_y + 18 * scale + gesture * 0.6),
            width=arm_w,
        )
    else:
        _draw_jointed_limb(
            draw,
            (front_sx, shoulder_y + 10 * scale),
            (front_sx + facing * 28 * scale, shoulder_y + 60 * scale),
            (front_sx + facing * 18 * scale - walk_swing * 16 * scale, shoulder_y + 106 * scale),
            width=arm_w,
        )

    # 4. Head on top
    _draw_stylized_head(draw, x, head_cy, head_r, mood=mood, blink_amount=blink_amount, talk_open=talk_open, facing=facing, accessory=accessory)


def _draw_chickens(draw: ImageDraw.ImageDraw, x: float, ground_y: float, scale: float, t: float, facing: int):
    """Draws the pair of Chickens: white hen & orange hen with bright red combs pecking."""
    hens = [
        (-52 * scale, (242, 234, 218), 0.0, 1),
        (48 * scale, (218, 124, 58), 1.4, -1),
    ]
    for dx, body_col, phase, hen_dir in hens:
        hx = x + dx
        peck = max(0.0, math.sin(t * 5.0 + phase)) * 16 * scale
        hy = ground_y - 34 * scale + peck * 0.45

        draw.ellipse([hx - 32 * scale, ground_y - 8 * scale, hx + 32 * scale, ground_y + 8 * scale], fill=(35, 24, 16, 90))
        # Stick legs
        for lx in (-10 * scale, 10 * scale):
            draw.line([(hx + lx, hy + 18 * scale), (hx + lx, ground_y)], fill=(196, 126, 48), width=max(4, int(5 * scale)))
        # Plump hen body
        draw.ellipse([hx - 34 * scale, hy - 22 * scale, hx + 34 * scale, hy + 26 * scale], fill=body_col, outline=OUTLINE, width=4)
        # Head nodding
        head_x = hx + hen_dir * 26 * scale
        head_y = hy - 18 * scale + peck * 0.7
        hr = 18 * scale
        draw.ellipse([head_x - hr, head_y - hr, head_x + hr, head_y + hr], fill=body_col, outline=OUTLINE, width=4)
        # Red comb
        for ci in range(3):
            cx = head_x + (ci - 1) * 7 * scale
            draw.ellipse([cx - 5 * scale, head_y - hr - 8 * scale, cx + 5 * scale, head_y - hr + 4 * scale], fill=(214, 58, 44), outline=OUTLINE, width=2)
        # Dot eye & orange beak
        draw.ellipse([head_x + hen_dir * 6 * scale - 3, head_y - 5 * scale, head_x + hen_dir * 6 * scale + 3, head_y + 1 * scale], fill=OUTLINE)
        bx0 = head_x + hen_dir * hr
        draw.polygon([(bx0, head_y - 4 * scale), (bx0 + hen_dir * 14 * scale, head_y + 2 * scale), (bx0, head_y + 7 * scale)], fill=(232, 152, 46), outline=OUTLINE, width=2)


def draw_story_prop(draw: ImageDraw.ImageDraw, prop: str, cx: float, ground_y: float, scale: float, t: float):
    """Renders animated golden-hour storybook props between characters."""
    if prop in ("seeds", "sprout", "orchard"):
        if prop == "seeds":
            for i in range(5):
                sx = cx + (i - 2) * 26 * scale
                drop_y = ground_y - 12 * scale - abs(math.sin(t * 4.5 + i)) * 22 * scale
                draw.ellipse([sx - 8 * scale, drop_y - 11 * scale, sx + 8 * scale, drop_y + 11 * scale], fill=(238, 192, 62), outline=OUTLINE, width=3)
        elif prop == "sprout":
            draw.line([(cx, ground_y), (cx, ground_y - 68 * scale)], fill=(78, 138, 62), width=7)
            draw.ellipse([cx - 32 * scale, ground_y - 82 * scale, cx, ground_y - 54 * scale], fill=(104, 168, 76), outline=OUTLINE, width=3)
            draw.ellipse([cx, ground_y - 90 * scale, cx + 34 * scale, ground_y - 60 * scale], fill=(122, 184, 84), outline=OUTLINE, width=3)
        else:  # orchard (lush layered tree canopy behind characters)
            draw.rectangle([cx - 22 * scale, ground_y - 310 * scale, cx + 22 * scale, ground_y], fill=(112, 74, 46), outline=OUTLINE, width=5)
            # Branches
            draw.line([(cx, ground_y - 240 * scale), (cx - 75 * scale, ground_y - 320 * scale)], fill=(112, 74, 46), width=14)
            draw.line([(cx, ground_y - 255 * scale), (cx + 80 * scale, ground_y - 330 * scale)], fill=(112, 74, 46), width=14)
            # Multi-puff stylized foliage canopy
            canopies = [
                (-85, -355, 88, (72, 128, 56)),
                (85, -360, 88, (82, 138, 62)),
                (0, -430, 108, (94, 152, 68)),
            ]
            for dx, dy, cr, col in canopies:
                draw.ellipse([cx + dx * scale - cr * scale, ground_y + dy * scale - cr * scale,
                              cx + dx * scale + cr * scale, ground_y + dy * scale + cr * scale], fill=col, outline=OUTLINE, width=5)
            for fx, fy in [(-95, -365), (-40, -435), (25, -460), (92, -355), (0, -370), (-55, -320), (60, -325)]:
                ox, oy = cx + fx * scale, ground_y + fy * scale
                draw.ellipse([ox - 13 * scale, oy - 13 * scale, ox + 13 * scale, oy + 13 * scale], fill=(238, 136, 44), outline=OUTLINE, width=3)

    elif prop in ("bucket", "leaking_bucket", "barrel"):
        bw, bh = 56 * scale, 96 * scale
        draw.rounded_rectangle([cx - bw, ground_y - bh, cx + bw, ground_y], radius=14, fill=(146, 98, 56), outline=OUTLINE, width=5)
        for band_y in [ground_y - bh * 0.72, ground_y - bh * 0.28]:
            draw.line([(cx - bw + 2, band_y), (cx + bw - 2, band_y)], fill=(72, 68, 66), width=7)
        if prop == "leaking_bucket":
            # Animated water droplets leaking onto ground
            for i in range(4):
                drop_p = (t * 2.2 + i * 0.25) % 1.0
                dx = cx + bw - 6 * scale
                dy = (ground_y - bh * 0.65) + drop_p * (bh * 0.65)
                draw.ellipse([dx - 5, dy - 7, dx + 5, dy + 7], fill=(122, 188, 224), outline=OUTLINE, width=2)
            # Puddle
            pw = 48 * scale + math.sin(t * 4.0) * 6
            draw.ellipse([cx + 12 * scale, ground_y - 6, cx + 12 * scale + pw, ground_y + 10], fill=(116, 182, 218), outline=OUTLINE, width=2)

    elif prop == "coins":
        for i in range(4):
            cy = ground_y - (12 + i * 16) * scale
            draw.ellipse([cx - 32 * scale, cy - 10 * scale, cx + 32 * scale, cy + 10 * scale], fill=(242, 198, 58), outline=OUTLINE, width=3)
        # Golden sparkle
        sp = 10 + 5 * abs(math.sin(t * 6.0))
        sy = ground_y - 78 * scale
        draw.line([(cx - sp, sy), (cx + sp, sy)], fill=(255, 245, 165), width=4)
        draw.line([(cx, sy - sp), (cx, sy + sp)], fill=(255, 245, 165), width=4)

    elif prop == "fish":
        # Leaping fish above golden water arc
        fy = ground_y - 75 * scale - abs(math.sin(t * 3.5)) * 45 * scale
        draw.ellipse([cx - 38 * scale, fy - 18 * scale, cx + 38 * scale, fy + 18 * scale], fill=(224, 162, 82), outline=OUTLINE, width=4)
        draw.polygon([(cx - 36 * scale, fy), (cx - 56 * scale, fy - 16 * scale), (cx - 56 * scale, fy + 16 * scale)], fill=(214, 146, 68), outline=OUTLINE, width=3)


def draw_word_captions(
    frame: Image.Image,
    words_window: List[Tuple[str, bool]],
    y_pos: int,
    font_regular: ImageFont.FreeTypeFont,
    font_active: ImageFont.FreeTypeFont,
):
    """
    Draws BIG bold white word-by-word captions with heavy black outline,
    highlighting the currently spoken word cleanly in warm gold.
    """
    if not words_window:
        return
    draw = ImageDraw.Draw(frame)

    # Measure total width to center the phrase cleanly
    space_w = 18
    widths = []
    for word, is_active in words_window:
        fnt = font_active if is_active else font_regular
        bbox = draw.textbbox((0, 0), word, font=fnt)
        widths.append(bbox[2] - bbox[0])

    total_w = sum(widths) + space_w * (len(words_window) - 1)
    cur_x = (frame.width - total_w) // 2

    for idx, (word, is_active) in enumerate(words_window):
        fnt = font_active if is_active else font_regular
        fill_col = (255, 224, 72) if is_active else (255, 255, 255)
        draw.text(
            (cur_x, y_pos),
            word,
            font=fnt,
            fill=fill_col,
            stroke_width=7,
            stroke_fill=(0, 0, 0),
            anchor="lm",
        )
        cur_x += widths[idx] + space_w


class ParableVideoDirector:
    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 30):
        self.width = width
        self.height = height
        self.fps = fps
        self.bg_cache = {}
        self.overscan_w = int(width * 1.18)
        self.overscan_h = int(height * 1.18)
        self._load_backgrounds()
        self._init_fonts()
        self._init_vignette()

        # Seed consistent dust motes floating in golden sunlight
        rng = random.Random(42)
        self.motes = [
            (rng.uniform(0, width), rng.uniform(150, height - 350), rng.uniform(3, 8), rng.uniform(12, 30), rng.uniform(0, 6.28))
            for _ in range(28)
        ]

    def _load_backgrounds(self):
        for key, filename in [("village", "village.jpg"), ("farm", "farm.jpg"), ("river", "river.jpg")]:
            p = os.path.join(ASSETS_DIR, filename)
            if os.path.exists(p):
                im = Image.open(p).convert("RGB").resize((self.overscan_w, self.overscan_h), Image.Resampling.LANCZOS)
                self.bg_cache[key] = im
        # Fallbacks if any file missing
        if "village" not in self.bg_cache:
            self.bg_cache["village"] = Image.new("RGB", (self.overscan_w, self.overscan_h), (218, 178, 126))
        self.bg_cache.setdefault("farm", self.bg_cache["village"])
        self.bg_cache.setdefault("river", self.bg_cache["village"])
        self.bg_cache["bridge"] = self.bg_cache["river"]
        self.bg_cache["market"] = self.bg_cache["village"]

    def _init_fonts(self):
        candidates = [
            "C:/Windows/Fonts/impact.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                self.font_reg = ImageFont.truetype(path, 66)
                self.font_act = ImageFont.truetype(path, 74)
                return
        self.font_reg = ImageFont.load_default()
        self.font_act = ImageFont.load_default()

    def _init_vignette(self):
        vig = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        d = ImageDraw.Draw(vig)
        # Warm subtle golden top glow + darker lower margin for white caption pop
        d.rectangle([0, self.height - 460, self.width, self.height], fill=(16, 10, 6, 95))
        self.bottom_scrim = vig.filter(ImageFilter.GaussianBlur(radius=45))

    def _get_camera_frame(self, setting: str, camera: str, scene_progress: float) -> Image.Image:
        bg = self.bg_cache.get(setting, self.bg_cache["village"])
        p = _ease_in_out(scene_progress)

        if camera == "pan":
            zoom = 1.12
            crop_w = int(self.overscan_w / zoom)
            crop_h = int(self.overscan_h / zoom)
            max_dx = self.overscan_w - crop_w
            x0 = int(_lerp(0, max_dx, p))
            y0 = (self.overscan_h - crop_h) // 2
        elif camera == "top-down":
            zoom = _lerp(1.06, 1.18, p)
            crop_w = int(self.overscan_w / zoom)
            crop_h = int(self.overscan_h / zoom)
            x0 = (self.overscan_w - crop_w) // 2
            y0 = int(_lerp(self.overscan_h - crop_h, max(0, self.overscan_h - crop_h - 40), 1.0 - p))
        else:  # slow push-in
            zoom = _lerp(1.00, 1.14, p)
            crop_w = int(self.overscan_w / zoom)
            crop_h = int(self.overscan_h / zoom)
            x0 = (self.overscan_w - crop_w) // 2
            y0 = (self.overscan_h - crop_h) // 2

        cropped = bg.crop((x0, y0, x0 + crop_w, y0 + crop_h))
        return cropped.resize((self.width, self.height), Image.Resampling.BILINEAR).convert("RGBA")

    def render_video(
        self,
        episode: dict,
        word_timings: List[dict],
        audio_path: str,
        output_mp4: str,
        total_duration: float,
        ffmpeg_exe: str,
    ):
        scenes = episode["scenes"]
        # Map cumulative timestamps across scenes scaled cleanly to total_duration
        raw_total = sum(float(s.get("duration_sec", 4.5)) for s in scenes) or total_duration
        scale_t = total_duration / raw_total

        scene_spans = []
        cursor = 0.4  # after brief 0.4s lead
        avail = max(1.0, total_duration - 0.8)
        for s in scenes:
            dur = (float(s.get("duration_sec", 4.5)) / raw_total) * avail
            scene_spans.append((cursor, cursor + dur, s))
            cursor += dur

        total_frames = int(math.ceil(total_duration * self.fps))
        cmd = [
            ffmpeg_exe, "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}",
            "-pix_fmt", "rgb24",
            "-r", str(self.fps),
            "-i", "-",
            "-i", audio_path,
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            output_mp4,
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        for f_idx in range(total_frames):
            t = f_idx / float(self.fps)

            # Find active scene
            cur_start, cur_end, cur_scene = scene_spans[-1]
            for s0, s1, sc in scene_spans:
                if s0 <= t < s1:
                    cur_start, cur_end, cur_scene = s0, s1, sc
                    break

            scene_dur = max(0.5, cur_end - cur_start)
            scene_p = _clamp((t - cur_start) / scene_dur, 0.0, 1.0)

            frame = self._get_camera_frame(
                cur_scene.get("setting", "village"),
                cur_scene.get("camera", "slow push-in"),
                scene_p,
            )
            frame.alpha_composite(self.bottom_scrim)
            draw = ImageDraw.Draw(frame, "RGBA")

            # Floating golden dust motes
            for mx0, my0, mr, mspeed, mphase in self.motes:
                mx = (mx0 + math.sin(t * 0.7 + mphase) * 28) % self.width
                my = (my0 - t * mspeed) % (self.height - 400) + 120
                draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 232, 165, 110))

            # Story prop & cast layout
            ground_y = 1480
            prop = cur_scene.get("prop", "barrel")
            chars = cur_scene.get("characters", ["Poor man"])
            mood = cur_scene.get("mood", "calm")

            # Arrange 1-3 characters cleanly around props without ever blocking the central prop!
            enter_p = _ease_in_out(_clamp((t - cur_start) / 0.55, 0.0, 1.0))
            human_chars = [c for c in chars if c != "Chickens"]
            has_chickens = "Chickens" in chars

            # Prop placement: centered cleanly between left/right characters
            prop_x = self.width // 2
            draw_story_prop(draw, prop, prop_x, ground_y + 10, scale=1.18, t=t)

            if len(human_chars) == 0:
                human_slots = []
            elif len(human_chars) == 1:
                human_slots = [(self.width * 0.34, 1.08, 1)]
            else:
                human_slots = [(self.width * 0.23, 1.02, 1), (self.width * 0.77, 1.02, -1)]

            for idx, role in enumerate(human_chars[:2]):
                tx, cscale, facing = human_slots[idx]
                slide_offset = (-65 if facing > 0 else 65) * (1.0 - enter_p)
                pose = "walk" if enter_p < 0.95 else ("point" if idx == 0 and mood in ("wise", "triumph") else "talk")
                draw_character(
                    draw,
                    role=role,
                    x=tx + slide_offset,
                    ground_y=ground_y,
                    scale=cscale,
                    t=t,
                    mood=mood,
                    pose=pose,
                    facing=facing,
                    seed_offset=idx * 1.1,
                )

            if has_chickens:
                # Place chickens neatly in foreground corner away from prop
                chk_x = self.width * (0.82 if len(human_chars) <= 1 else 0.50 if prop == "orchard" else 0.85)
                chk_y = ground_y + 42
                draw_character(draw, "Chickens", x=chk_x, ground_y=chk_y, scale=0.95, t=t, mood=mood, pose="idle", facing=-1, seed_offset=2.2)

            # Word-by-word synced captions (big white bold + black outline, 3-word rolling window)
            if word_timings:
                active_idx = -1
                for wi, winfo in enumerate(word_timings):
                    if winfo["start"] <= t <= winfo["end"] + 0.12:
                        active_idx = wi
                        break
                    elif winfo["start"] <= t:
                        active_idx = wi
                if active_idx >= 0:
                    chunk_start = (active_idx // 3) * 3
                    chunk = word_timings[chunk_start:chunk_start + 3]
                    window = [(w["word"].upper(), (chunk_start + ci) == active_idx) for ci, w in enumerate(chunk)]
                    draw_word_captions(frame, window, y_pos=1605, font_regular=self.font_reg, font_active=self.font_act)

            proc.stdin.write(frame.convert("RGB").tobytes())
            if f_idx % 150 == 0:
                print(f"[PARABLE DIRECTOR] Rendered frame {f_idx}/{total_frames} ({t:.1f}s / {total_duration:.1f}s)")

        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg encoding failed with code {ret}")
        print(f"[PARABLE DIRECTOR] Exported 1080x1920 parable video: {output_mp4}")
