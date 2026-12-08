#!/usr/bin/env python3
"""
LIVING 2.5D STYLIZED PARABLE ANIMATION ENGINE (1080x1920, 30 FPS)
Continuous full-frame animation so NO scene looks like a static image:
- Characters continuously walk, pace, kneel/bend, gesture, blink, and talk
- Animated props move in arcs (tossed coins, scattering seeds, splashing water,
  leaping fish with droplets, gently swaying orchard canopy)
- Living atmosphere overlays: drifting painted clouds, flapping sunset birds,
  sweeping golden-hour sunbeams, shimmering river water highlights, dust motes
- Dynamic multi-mode camera tracking (slow push-in, pan, top-down, handheld sway)
- Big bold white word-by-word captions with heavy black outline
"""

import math
import os
import random
import subprocess
from typing import List, Tuple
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
    x0, y0, x1, y1 = cx - radius, cy - radius, cx + radius, cy + radius
    draw.ellipse([x0, y0, x1, y1], fill=SKIN, outline=OUTLINE, width=5)

    draw.arc([x0 + 6, y0 + 6, x1 - 6, y1 - 6], start=105, end=235, fill=SKIN_SHADOW, width=10)
    draw.arc([x0 + 6, y0 + 6, x1 - 6, y1 - 6], start=295, end=35, fill=SKIN_HIGHLIGHT, width=6)

    cheek_r = radius * 0.16
    cheek_y = cy + radius * 0.16
    draw.ellipse([cx - radius * 0.56 - cheek_r, cheek_y - cheek_r * 0.65,
                  cx - radius * 0.56 + cheek_r, cheek_y + cheek_r * 0.65], fill=(224, 152, 126))
    draw.ellipse([cx + radius * 0.56 - cheek_r, cheek_y - cheek_r * 0.65,
                  cx + radius * 0.56 + cheek_r, cheek_y + cheek_r * 0.65], fill=(224, 152, 126))

    look_x = facing * radius * 0.12
    eye_dx = radius * 0.29
    eye_y = cy - radius * 0.05
    eye_r = max(5, int(radius * 0.095))

    for side in (-1, 1):
        ex = cx + look_x + side * eye_dx
        if blink_amount > 0.4:
            draw.line([(ex - eye_r - 2, eye_y), (ex + eye_r + 2, eye_y)], fill=OUTLINE, width=4)
        else:
            draw.ellipse([ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r], fill=OUTLINE)
            draw.ellipse([ex - 2, eye_y - eye_r + 2, ex + 2, eye_y - eye_r + 6], fill=(255, 245, 220))

    if accessory == "MONOCLE":
        mx = cx + look_x + eye_dx
        mr = radius * 0.24
        draw.ellipse([mx - mr, eye_y - mr, mx + mr, eye_y + mr], outline=(235, 190, 62), width=5)
        draw.arc([mx - mr + 4, eye_y - mr + 4, mx + mr - 4, eye_y + mr - 4], start=210, end=270, fill=(255, 248, 210), width=3)
        draw.line([(mx + mr - 2, eye_y + 4), (mx + mr + 8, cy + radius * 0.85)], fill=(215, 168, 52), width=3)

    brow_y = eye_y - radius * 0.28
    brow_w = radius * 0.21
    for side in (-1, 1):
        bx = cx + look_x + side * eye_dx
        if mood == "tension":
            dy = -6 * side
            draw.line([(bx - brow_w, brow_y - dy), (bx + brow_w, brow_y + dy)], fill=OUTLINE, width=5)
        elif mood == "triumph":
            draw.arc([bx - brow_w, brow_y - 12, bx + brow_w, brow_y + 8], start=190, end=350, fill=OUTLINE, width=5)
        elif mood == "wise":
            draw.arc([bx - brow_w, brow_y - 10, bx + brow_w, brow_y + 6], start=195, end=345, fill=OUTLINE, width=5)
        else:
            draw.arc([bx - brow_w, brow_y - 8, bx + brow_w, brow_y + 8], start=200, end=340, fill=OUTLINE, width=5)

    my = cy + radius * 0.36
    mw = radius * 0.24
    if talk_open > 0.28:
        mh = radius * (0.08 + 0.15 * talk_open)
        draw.ellipse([cx + look_x - mw * 0.7, my - mh * 0.6, cx + look_x + mw * 0.7, my + mh], fill=(128, 56, 48), outline=OUTLINE, width=4)
    elif mood == "tension":
        draw.arc([cx + look_x - mw, my - 4, cx + look_x + mw, my + 18], start=200, end=340, fill=OUTLINE, width=4)
    elif mood in ("triumph", "wise"):
        draw.arc([cx + look_x - mw, my - 12, cx + look_x + mw, my + 12], start=15, end=165, fill=OUTLINE, width=4)
    else:
        draw.line([(cx + look_x - mw * 0.7, my), (cx + look_x + mw * 0.7, my - 2)], fill=OUTLINE, width=4)

    if accessory == "CAP":
        cap_y = cy - radius * 0.52
        draw.chord([cx - radius * 0.98, cy - radius * 1.16, cx + radius * 0.98, cap_y + 22], start=175, end=365, fill=(116, 78, 52), outline=OUTLINE, width=5)
        brim_x0 = cx - radius * 0.3 if facing > 0 else cx - radius * 1.15
        brim_x1 = cx + radius * 1.15 if facing > 0 else cx + radius * 0.3
        draw.rounded_rectangle([brim_x0, cap_y - 2, brim_x1, cap_y + 14], radius=7, fill=(92, 60, 38), outline=OUTLINE, width=4)
    elif accessory == "BUN":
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
    pose: str = "walk",
    facing: int = 1,
    seed_offset: float = 0.0,
    walk_speed: float = 8.0,
    bend_amount: float = 0.0,
    raise_arms: float = 0.0,
):
    """
    Renders a continuously animated 2.5D character anchored at (x, ground_y).
    Supports walking stride, bending/kneeling (bend_amount 0..1), cheering/raising arms,
    expressive hand gesturing, blinking, and speech sync.
    """
    if role == "Chickens":
        _draw_chickens(draw, x, ground_y, scale, t, facing)
        return

    blink_cycle = (t + seed_offset) % 2.7
    blink_amount = 1.0 if 2.48 <= blink_cycle <= 2.64 else 0.0
    is_walking = pose == "walk"

    stride_phase = t * walk_speed + seed_offset
    walk_bob = abs(math.sin(stride_phase)) * 12.0 * scale if is_walking else math.sin(t * 4.5 + seed_offset) * 6.0 * scale
    lean_x = facing * (14.0 * bend_amount + (8.0 if is_walking else 0.0)) * scale
    crouch_drop = 38.0 * bend_amount * scale
    talk_open = abs(math.sin(t * 10.5 + seed_offset)) * (0.85 if pose in ("talk", "point") else 0.28)
    walk_swing = math.sin(stride_phase) if is_walking else 0.0

    # Ground contact shadow
    sh_w = (76 if role == "Rich man" else 62) * scale
    sh_h = 16 * scale
    draw.ellipse([x - sh_w, ground_y - sh_h, x + sh_w, ground_y + sh_h], fill=(35, 24, 16, 115))

    leg_h = 128 * scale - crouch_drop * 0.65
    torso_h = 148 * scale
    head_r = 68 * scale

    hip_x = x + lean_x * 0.25
    hip_y = ground_y - leg_h + walk_bob * 0.55 + crouch_drop * 0.35
    torso_cx = x + lean_x * 0.75
    shoulder_y = hip_y - torso_h + 24 * scale + crouch_drop * 0.2
    head_cx = x + lean_x * 1.15
    head_cy = hip_y - torso_h - head_r * 0.78 + walk_bob + crouch_drop * 0.18

    # 1. Articulated Stick Legs with real knee bend during walk or crouch
    stride = walk_swing * 38 * scale
    foot_lift_l = max(0.0, -walk_swing) * 20 * scale
    foot_lift_r = max(0.0, walk_swing) * 20 * scale
    hip_dx = (26 if role == "Rich man" else 20) * scale
    knee_bend = (22.0 * bend_amount + (10.0 if is_walking else 0.0)) * facing * scale

    _draw_jointed_limb(
        draw,
        (hip_x - hip_dx, hip_y - 6 * scale),
        (hip_x - hip_dx - stride * 0.4 + knee_bend, hip_y + leg_h * 0.50),
        (x - hip_dx - stride, ground_y - foot_lift_l),
        width=max(7, int(11 * scale)),
    )
    _draw_jointed_limb(
        draw,
        (hip_x + hip_dx, hip_y - 6 * scale),
        (hip_x + hip_dx + stride * 0.4 + knee_bend, hip_y + leg_h * 0.50),
        (x + hip_dx + stride, ground_y - foot_lift_r),
        width=max(7, int(11 * scale)),
    )
    boot_w, boot_h = 18 * scale, 10 * scale
    for bx, by in [(x - hip_dx - stride, ground_y - foot_lift_l), (x + hip_dx + stride, ground_y - foot_lift_r)]:
        draw.ellipse([bx - boot_w * 0.6, by - boot_h, bx + boot_w * (1.1 if facing > 0 else 0.6), by + boot_h * 0.5], fill=OUTLINE)

    # 2. Torso
    if role == "Rich man":
        tw = 74 * scale
        draw.ellipse([torso_cx - tw, shoulder_y - 14 * scale, torso_cx + tw, hip_y + 18 * scale], fill=(54, 96, 62), outline=OUTLINE, width=5)
        draw.arc([torso_cx - tw + 6, shoulder_y - 8 * scale, torso_cx + tw - 6, hip_y + 12 * scale], start=280, end=40, fill=(84, 134, 88), width=6)
        draw.arc([torso_cx - tw + 6, shoulder_y - 8 * scale, torso_cx + tw - 6, hip_y + 12 * scale], start=110, end=230, fill=(38, 70, 44), width=8)
        vw = 44 * scale
        draw.ellipse([torso_cx - vw, shoulder_y - 8 * scale, torso_cx + vw, hip_y + 12 * scale], fill=(217, 167, 54), outline=OUTLINE, width=4)
        draw.arc([torso_cx - vw + 5, shoulder_y - 2 * scale, torso_cx + vw - 5, hip_y + 6 * scale], start=285, end=35, fill=(244, 206, 98), width=4)
        for bi in range(3):
            by = shoulder_y + (28 + bi * 32) * scale
            draw.ellipse([torso_cx - 5 * scale, by - 5 * scale, torso_cx + 5 * scale, by + 5 * scale], fill=(246, 214, 96), outline=OUTLINE, width=2)
        accessory = "MONOCLE"
        arm_anchor_x = tw * 0.85

    elif role == "Woman":
        tw_top = 40 * scale
        tw_bot = 68 * scale
        draw.polygon(
            [
                (torso_cx - tw_top, shoulder_y - 10 * scale),
                (torso_cx + tw_top, shoulder_y - 10 * scale),
                (torso_cx + tw_bot, hip_y + 26 * scale),
                (torso_cx - tw_bot, hip_y + 26 * scale),
            ],
            fill=(70, 118, 76),
            outline=OUTLINE,
            width=5,
        )
        draw.line([(torso_cx + tw_top - 4, shoulder_y - 4 * scale), (torso_cx + tw_bot - 5, hip_y + 20 * scale)], fill=(104, 156, 104), width=5)
        draw.polygon(
            [
                (torso_cx - 24 * scale, shoulder_y + 38 * scale),
                (torso_cx + 24 * scale, shoulder_y + 38 * scale),
                (torso_cx + 36 * scale, hip_y + 24 * scale),
                (torso_cx - 36 * scale, hip_y + 24 * scale),
            ],
            fill=(232, 216, 186),
            outline=OUTLINE,
            width=3,
        )
        accessory = "BUN"
        arm_anchor_x = tw_top * 0.9

    else:
        tw = 44 * scale
        draw.rounded_rectangle(
            [torso_cx - tw, shoulder_y - 12 * scale, torso_cx + tw, hip_y + 12 * scale],
            radius=int(24 * scale),
            fill=(124, 82, 54),
            outline=OUTLINE,
            width=5,
        )
        draw.line([(torso_cx - tw + 6, shoulder_y + 8 * scale), (torso_cx - tw + 6, hip_y - 8 * scale)], fill=(96, 62, 40), width=7)
        draw.line([(torso_cx + tw - 6, shoulder_y + 8 * scale), (torso_cx + tw - 6, hip_y - 8 * scale)], fill=(162, 114, 78), width=5)
        px0, py0 = torso_cx + 6 * scale, shoulder_y + 26 * scale
        pw, ph = 26 * scale, 28 * scale
        draw.rectangle([px0, py0, px0 + pw, py0 + ph], fill=(182, 142, 98), outline=OUTLINE, width=3)
        draw.line([(px0 - 4 * scale, py0 + 8 * scale), (px0 + 5 * scale, py0 + 8 * scale)], fill=OUTLINE, width=2)
        draw.line([(px0 + pw - 5 * scale, py0 + ph - 8 * scale), (px0 + pw + 4 * scale, py0 + ph - 8 * scale)], fill=OUTLINE, width=2)
        accessory = "CAP"
        arm_anchor_x = tw * 0.92

    # 3. Dynamic Stick Arms (big expressive gestures / reaching down / cheering up / swinging)
    gesture = math.sin(t * 6.5 + seed_offset) * 28 * scale
    arm_w = max(6, int(10 * scale))

    back_sx = torso_cx - facing * arm_anchor_x
    front_sx = torso_cx + facing * arm_anchor_x

    if raise_arms > 0.35:
        # Both arms lifting in amazement / celebration
        lift = raise_arms * 72 * scale
        _draw_jointed_limb(draw, (back_sx, shoulder_y + 10 * scale), (back_sx - facing * 45 * scale, shoulder_y - lift * 0.4), (back_sx - facing * 34 * scale, shoulder_y - lift + gesture * 0.4), width=arm_w)
        _draw_jointed_limb(draw, (front_sx, shoulder_y + 10 * scale), (front_sx + facing * 45 * scale, shoulder_y - lift * 0.4), (front_sx + facing * 34 * scale, shoulder_y - lift - gesture * 0.4), width=arm_w)
    elif bend_amount > 0.35:
        # Reaching down toward prop / soil
        _draw_jointed_limb(draw, (back_sx, shoulder_y + 10 * scale), (back_sx - facing * 24 * scale, shoulder_y + 58 * scale), (back_sx - facing * 10 * scale, shoulder_y + 104 * scale), width=arm_w)
        _draw_jointed_limb(draw, (front_sx, shoulder_y + 10 * scale), (front_sx + facing * 52 * scale, shoulder_y + 52 * scale), (front_sx + facing * 78 * scale, shoulder_y + 108 * scale + gesture * 0.4), width=arm_w)
    elif is_walking:
        arm_swing = walk_swing * 34 * scale
        _draw_jointed_limb(draw, (back_sx, shoulder_y + 10 * scale), (back_sx - facing * 22 * scale, shoulder_y + 58 * scale), (back_sx + arm_swing, shoulder_y + 106 * scale), width=arm_w)
        _draw_jointed_limb(draw, (front_sx, shoulder_y + 10 * scale), (front_sx + facing * 22 * scale, shoulder_y + 58 * scale), (front_sx - arm_swing, shoulder_y + 106 * scale), width=arm_w)
    elif mood == "tension":
        _draw_jointed_limb(draw, (back_sx, shoulder_y + 10 * scale), (back_sx - facing * 40 * scale, shoulder_y + 38 * scale), (back_sx - facing * 28 * scale, shoulder_y - 12 * scale - gesture * 0.4), width=arm_w)
        _draw_jointed_limb(draw, (front_sx, shoulder_y + 10 * scale), (front_sx + facing * 48 * scale, shoulder_y + 18 * scale), (front_sx + facing * 36 * scale, shoulder_y - 28 * scale + gesture * 0.5), width=arm_w)
    else:
        _draw_jointed_limb(draw, (back_sx, shoulder_y + 10 * scale), (back_sx - facing * 26 * scale, shoulder_y + 62 * scale), (back_sx - facing * 12 * scale, shoulder_y + 105 * scale + gesture * 0.25), width=arm_w)
        _draw_jointed_limb(draw, (front_sx, shoulder_y + 10 * scale), (front_sx + facing * 44 * scale, shoulder_y + 40 * scale), (front_sx + facing * 78 * scale, shoulder_y + 10 * scale + gesture * 0.7), width=arm_w)

    # 4. Head
    _draw_stylized_head(draw, head_cx, head_cy, head_r, mood=mood, blink_amount=blink_amount, talk_open=talk_open, facing=facing, accessory=accessory)


def _draw_chickens(draw: ImageDraw.ImageDraw, base_x: float, ground_y: float, scale: float, t: float, facing: int):
    """Pair of chickens actively pecking, hopping, and fluttering along the ground."""
    hens = [
        (-56 * scale, (242, 234, 218), 0.0, 1),
        (52 * scale, (218, 124, 58), 1.4, -1),
    ]
    for dx, body_col, phase, hen_dir in hens:
        # Chickens strut gently back and forth
        wander = math.sin(t * 2.2 + phase) * 34 * scale
        hx = base_x + dx + wander
        strut_dir = 1 if math.cos(t * 2.2 + phase) >= 0 else -1
        peck = max(0.0, math.sin(t * 5.8 + phase)) * 18 * scale
        hop = abs(math.sin(t * 7.0 + phase)) * 10 * scale
        hy = ground_y - 34 * scale - hop + peck * 0.45

        draw.ellipse([hx - 32 * scale, ground_y - 8 * scale, hx + 32 * scale, ground_y + 8 * scale], fill=(35, 24, 16, 95))
        step = math.sin(t * 9.0 + phase) * 9 * scale
        draw.line([(hx - 9 * scale, hy + 18 * scale), (hx - 9 * scale + step, ground_y - hop * 0.4)], fill=(196, 126, 48), width=max(4, int(5 * scale)))
        draw.line([(hx + 9 * scale, hy + 18 * scale), (hx + 9 * scale - step, ground_y - hop * 0.4)], fill=(196, 126, 48), width=max(4, int(5 * scale)))
        draw.ellipse([hx - 34 * scale, hy - 22 * scale, hx + 34 * scale, hy + 26 * scale], fill=body_col, outline=OUTLINE, width=4)

        head_x = hx + strut_dir * 26 * scale
        head_y = hy - 18 * scale + peck * 0.75
        hr = 18 * scale
        draw.ellipse([head_x - hr, head_y - hr, head_x + hr, head_y + hr], fill=body_col, outline=OUTLINE, width=4)
        for ci in range(3):
            cx = head_x + (ci - 1) * 7 * scale
            draw.ellipse([cx - 5 * scale, head_y - hr - 8 * scale, cx + 5 * scale, head_y - hr + 4 * scale], fill=(214, 58, 44), outline=OUTLINE, width=2)
        draw.ellipse([head_x + strut_dir * 6 * scale - 3, head_y - 5 * scale, head_x + strut_dir * 6 * scale + 3, head_y + 1 * scale], fill=OUTLINE)
        bx0 = head_x + strut_dir * hr
        draw.polygon([(bx0, head_y - 4 * scale), (bx0 + strut_dir * 14 * scale, head_y + 2 * scale), (bx0, head_y + 7 * scale)], fill=(232, 152, 46), outline=OUTLINE, width=2)


def draw_story_prop(draw: ImageDraw.ImageDraw, prop: str, cx: float, ground_y: float, scale: float, t: float, scene_p: float):
    """Renders props with lively continuous motion (parabolic tosses, splashes, growing sprouts)."""
    if prop == "seeds":
        # Golden seeds showering/falling smoothly into earth
        for i in range(6):
            fall = (scene_p * 1.8 + i * 0.16) % 1.0
            sx = cx + (i - 2.5) * 30 * scale + math.sin(fall * 6.0 + i) * 8
            sy = (ground_y - 140 * scale) + fall * 130 * scale
            draw.ellipse([sx - 8 * scale, sy - 11 * scale, sx + 8 * scale, sy + 11 * scale], fill=(242, 194, 58), outline=OUTLINE, width=3)

    elif prop == "sprout":
        grow = _ease_in_out(_clamp(scene_p * 1.4, 0.15, 1.0))
        sway = math.sin(t * 3.5) * 10 * scale
        h = 85 * scale * grow
        draw.line([(cx, ground_y), (cx + sway * 0.4, ground_y - h)], fill=(78, 142, 62), width=8)
        draw.ellipse([cx + sway - 34 * scale * grow, ground_y - h - 14 * scale, cx + sway, ground_y - h + 14 * scale], fill=(104, 170, 76), outline=OUTLINE, width=3)
        draw.ellipse([cx + sway, ground_y - h - 20 * scale, cx + sway + 36 * scale * grow, ground_y - h + 8 * scale], fill=(122, 186, 84), outline=OUTLINE, width=3)

    elif prop == "orchard":
        sway = math.sin(t * 2.4) * 12 * scale
        draw.rectangle([cx - 22 * scale, ground_y - 310 * scale, cx + 22 * scale, ground_y], fill=(112, 74, 46), outline=OUTLINE, width=5)
        draw.line([(cx, ground_y - 240 * scale), (cx - 75 * scale + sway * 0.5, ground_y - 320 * scale)], fill=(112, 74, 46), width=14)
        draw.line([(cx, ground_y - 255 * scale), (cx + 80 * scale + sway * 0.5, ground_y - 330 * scale)], fill=(112, 74, 46), width=14)
        canopies = [(-85, -355, 88, (72, 128, 56)), (85, -360, 88, (82, 138, 62)), (0, -430, 108, (94, 152, 68))]
        for dx, dy, cr, col in canopies:
            draw.ellipse([cx + sway + dx * scale - cr * scale, ground_y + dy * scale - cr * scale,
                          cx + sway + dx * scale + cr * scale, ground_y + dy * scale + cr * scale], fill=col, outline=OUTLINE, width=5)
        for fx, fy in [(-95, -365), (-40, -435), (25, -460), (92, -355), (0, -370), (-55, -320), (60, -325)]:
            ox, oy = cx + sway + fx * scale, ground_y + fy * scale
            draw.ellipse([ox - 13 * scale, oy - 13 * scale, ox + 13 * scale, oy + 13 * scale], fill=(238, 136, 44), outline=OUTLINE, width=3)

    elif prop in ("bucket", "leaking_bucket", "barrel"):
        wobble = math.sin(t * 5.0) * (5 * scale if prop == "leaking_bucket" else 0)
        bw, bh = 56 * scale, 96 * scale
        draw.rounded_rectangle([cx + wobble - bw, ground_y - bh, cx + wobble + bw, ground_y], radius=14, fill=(146, 98, 56), outline=OUTLINE, width=5)
        for band_y in [ground_y - bh * 0.72, ground_y - bh * 0.28]:
            draw.line([(cx + wobble - bw + 2, band_y), (cx + wobble + bw - 2, band_y)], fill=(72, 68, 66), width=7)
        if prop == "leaking_bucket":
            for i in range(5):
                drop_p = (t * 2.8 + i * 0.20) % 1.0
                dx = cx + wobble + bw + drop_p * 26 * scale
                dy = (ground_y - bh * 0.65) + (drop_p * drop_p) * (bh * 0.65)
                draw.ellipse([dx - 5, dy - 7, dx + 5, dy + 7], fill=(122, 188, 224), outline=OUTLINE, width=2)
            pw = 54 * scale + math.sin(t * 5.0) * 10
            draw.ellipse([cx + 12 * scale, ground_y - 6, cx + 12 * scale + pw, ground_y + 12], fill=(116, 182, 218), outline=OUTLINE, width=2)

    elif prop == "coins":
        # Stacked coins + animated rising/spinning coin arcs
        for i in range(4):
            cy = ground_y - (12 + i * 16) * scale
            draw.ellipse([cx - 32 * scale, cy - 10 * scale, cx + 32 * scale, cy + 10 * scale], fill=(242, 198, 58), outline=OUTLINE, width=3)
        for ci in range(2):
            cp = (t * 1.4 + ci * 0.5) % 1.0
            arc_x = cx + (ci * 2 - 1) * _lerp(90, 10, cp) * scale
            arc_y = ground_y - 95 * scale - math.sin(cp * math.pi) * 120 * scale
            spin_w = max(5, int(16 * scale * abs(math.cos(cp * math.pi * 4.0))))
            draw.ellipse([arc_x - spin_w, arc_y - 16 * scale, arc_x + spin_w, arc_y + 16 * scale], fill=(250, 214, 72), outline=OUTLINE, width=3)

    elif prop == "fish":
        # Fish leaping in dynamic parabolic arc
        jump = (t * 0.9) % 1.0
        fx = cx + _lerp(-110, 110, jump) * scale
        fy = ground_y - 45 * scale - math.sin(jump * math.pi) * 165 * scale
        draw.ellipse([fx - 38 * scale, fy - 18 * scale, fx + 38 * scale, fy + 18 * scale], fill=(224, 162, 82), outline=OUTLINE, width=4)
        draw.polygon([(fx - 36 * scale, fy), (fx - 56 * scale, fy - 16 * scale), (fx - 56 * scale, fy + 16 * scale)], fill=(214, 146, 68), outline=OUTLINE, width=3)


def draw_living_atmosphere(frame: Image.Image, setting: str, t: float, motes: list):
    """Adds continuous environmental life: drifting clouds, birds flying, sunbeams, water sparkles."""
    w, h = frame.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay, "RGBA")

    # 1. Sweeping Warm Golden-Hour Sunbeams
    beam_shift = math.sin(t * 0.65) * 90.0
    for bi in range(2):
        bx = 160 + bi * 380 + beam_shift
        od.polygon(
            [(bx, 0), (bx + 180, 0), (bx + 540, h * 0.78), (bx + 260, h * 0.78)],
            fill=(255, 224, 140, 20),
        )

    # 2. Soft Drifting Fluffy Sky Clouds
    for ci in range(3):
        cx = ((t * (22 + ci * 9) + ci * 420) % (w + 360)) - 180
        cy = 150 + ci * 75
        for px, py, pr in [(-48, 8, 36), (0, -8, 48), (52, 10, 38)]:
            od.ellipse([cx + px - pr, cy + py - pr, cx + px + pr, cy + py + pr], fill=(255, 240, 212, 42))

    # 3. Flying Sunset Birds in Sky
    for bi in range(3):
        bx = (t * (75 + bi * 22) + bi * 280) % (w + 160) - 80
        by = 220 + bi * 42 + math.sin(t * 2.5 + bi) * 14
        flap = math.sin(t * 11.0 + bi * 1.7) * 10
        od.line([(bx - 18, by + flap), (bx, by), (bx + 18, by + flap)], fill=(78, 52, 36, 175), width=4)

    # 4. River Water Shimmer Sparkles (if river / bridge setting)
    if setting in ("river", "bridge"):
        for ri in range(10):
            rx = (ri * 137 + math.sin(t * 1.8 + ri) * 35) % w
            ry = 1020 + (ri * 41) % 280
            rw = 26 + 18 * math.sin(t * 4.5 + ri)
            alpha = int(110 + 70 * math.sin(t * 5.2 + ri))
            od.line([(rx - rw, ry), (rx + rw, ry)], fill=(255, 236, 170, max(30, alpha)), width=4)

    # 5. Floating Golden Dust Motes
    for mx0, my0, mr, mspeed, mphase in motes:
        mx = (mx0 + math.sin(t * 0.9 + mphase) * 38) % w
        my = (my0 - t * mspeed) % (h - 420) + 120
        od.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 235, 172, 130))

    frame.alpha_composite(overlay)


def draw_word_captions(
    frame: Image.Image,
    words_window: List[Tuple[str, bool]],
    y_pos: int,
    font_regular: ImageFont.FreeTypeFont,
    font_active: ImageFont.FreeTypeFont,
):
    if not words_window:
        return
    draw = ImageDraw.Draw(frame)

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
        self.overscan_w = int(width * 1.24)
        self.overscan_h = int(height * 1.24)
        self._load_backgrounds()
        self._init_fonts()
        self._init_vignette()

        rng = random.Random(42)
        self.motes = [
            (rng.uniform(0, width), rng.uniform(150, height - 350), rng.uniform(3, 8), rng.uniform(18, 42), rng.uniform(0, 6.28))
            for _ in range(34)
        ]

    def _load_backgrounds(self):
        for key, filename in [("village", "village.jpg"), ("farm", "farm.jpg"), ("river", "river.jpg")]:
            p = os.path.join(ASSETS_DIR, filename)
            if os.path.exists(p):
                im = Image.open(p).convert("RGB").resize((self.overscan_w, self.overscan_h), Image.Resampling.LANCZOS)
                self.bg_cache[key] = im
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
        d.rectangle([0, self.height - 460, self.width, self.height], fill=(16, 10, 6, 95))
        self.bottom_scrim = vig.filter(ImageFilter.GaussianBlur(radius=45))

    def _get_camera_frame(self, setting: str, camera: str, scene_progress: float, t: float) -> Image.Image:
        bg = self.bg_cache.get(setting, self.bg_cache["village"])
        p = _ease_in_out(scene_progress)

        # Gentle handheld cinematic micro-breathe so background stays subtly alive
        sway_x = math.sin(t * 1.1) * 8.0
        sway_y = math.cos(t * 0.9) * 6.0

        if camera == "pan":
            zoom = 1.16
            crop_w = int(self.overscan_w / zoom)
            crop_h = int(self.overscan_h / zoom)
            max_dx = self.overscan_w - crop_w - 16
            x0 = int(_clamp(_lerp(8, max_dx, p) + sway_x, 0, self.overscan_w - crop_w))
            y0 = int(_clamp((self.overscan_h - crop_h) // 2 + sway_y, 0, self.overscan_h - crop_h))
        elif camera == "top-down":
            zoom = _lerp(1.06, 1.22, p)
            crop_w = int(self.overscan_w / zoom)
            crop_h = int(self.overscan_h / zoom)
            x0 = int(_clamp((self.overscan_w - crop_w) // 2 + sway_x, 0, self.overscan_w - crop_w))
            y0 = int(_clamp(_lerp(self.overscan_h - crop_h, max(0, self.overscan_h - crop_h - 60), 1.0 - p), 0, self.overscan_h - crop_h))
        else:  # slow push-in
            zoom = _lerp(1.00, 1.18, p)
            crop_w = int(self.overscan_w / zoom)
            crop_h = int(self.overscan_h / zoom)
            x0 = int(_clamp((self.overscan_w - crop_w) // 2 + sway_x, 0, self.overscan_w - crop_w))
            y0 = int(_clamp((self.overscan_h - crop_h) // 2 + sway_y, 0, self.overscan_h - crop_h))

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
        raw_total = sum(float(s.get("duration_sec", 4.5)) for s in scenes) or total_duration

        scene_spans = []
        cursor = 0.4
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

            cur_idx = len(scene_spans) - 1
            cur_start, cur_end, cur_scene = scene_spans[-1]
            for s_i, (s0, s1, sc) in enumerate(scene_spans):
                if s0 <= t < s1:
                    cur_idx = s_i
                    cur_start, cur_end, cur_scene = s0, s1, sc
                    break

            scene_dur = max(0.5, cur_end - cur_start)
            scene_p = _clamp((t - cur_start) / scene_dur, 0.0, 1.0)
            setting = cur_scene.get("setting", "village")

            frame = self._get_camera_frame(
                setting,
                cur_scene.get("camera", "slow push-in"),
                scene_p,
                t,
            )
            draw_living_atmosphere(frame, setting, t, self.motes)
            frame.alpha_composite(self.bottom_scrim)
            draw = ImageDraw.Draw(frame, "RGBA")

            ground_y = 1480
            prop = cur_scene.get("prop", "barrel")
            chars = cur_scene.get("characters", ["Poor man"])
            mood = cur_scene.get("mood", "calm")

            draw_story_prop(draw, prop, self.width // 2, ground_y + 10, scale=1.18, t=t, scene_p=scene_p)

            # Continuous full-scene character choreography!
            human_chars = [c for c in chars if c != "Chickens"]
            has_chickens = "Chickens" in chars

            # Characters continuously travel, walk into center, pace, kneel, or celebrate across scene_p
            walk_travel = _ease_in_out(scene_p)
            if len(human_chars) == 1:
                if mood == "tension":
                    # Pace restlessly left-to-right and kneel down near prop
                    start_x = 180 if (cur_idx % 2 == 0) else 860
                    end_x = 420 if start_x < 500 else 660
                    tx = _lerp(start_x, end_x, walk_travel)
                    facing = 1 if end_x > start_x else -1
                    pose = "walk" if scene_p < 0.78 else "talk"
                    bend = max(0.0, math.sin((scene_p - 0.5) * math.pi)) * 0.75 if scene_p > 0.5 else 0.0
                    raise_a = 0.0
                elif mood == "triumph":
                    tx = _lerp(300, 440, walk_travel)
                    facing = 1
                    pose = "walk" if scene_p < 0.55 else "point"
                    bend = 0.0
                    raise_a = _clamp((scene_p - 0.50) * 2.0, 0.0, 1.0)
                else:
                    tx = _lerp(180, 440, walk_travel) if cur_idx % 2 == 0 else _lerp(820, 460, walk_travel)
                    facing = 1 if tx < 500 else -1
                    pose = "walk" if scene_p < 0.72 else "talk"
                    bend = 0.0
                    raise_a = 0.0

                cscale = _lerp(0.98, 1.12, walk_travel)
                draw_character(draw, human_chars[0], tx, ground_y, cscale, t, mood, pose, facing, 0.3, bend_amount=bend, raise_arms=raise_a)

            elif len(human_chars) >= 2:
                # Two characters walk steadily toward each other across the village road, converse/kneel/cheer
                lx = _lerp(110, 265, walk_travel)
                rx = _lerp(970, 815, walk_travel)
                pose_l = "walk" if scene_p < 0.65 else ("point" if mood in ("wise", "triumph") else "talk")
                pose_r = "walk" if scene_p < 0.65 else "talk"
                bend_r = max(0.0, math.sin(t * 2.4)) * 0.45 if mood == "tension" and scene_p > 0.5 else 0.0
                raise_l = _clamp((scene_p - 0.6) * 2.5, 0.0, 1.0) if mood == "triumph" else 0.0
                cscale = _lerp(0.95, 1.06, walk_travel)

                draw_character(draw, human_chars[0], lx, ground_y, cscale, t, mood, pose_l, 1, 0.0, raise_arms=raise_l)
                draw_character(draw, human_chars[1], rx, ground_y, cscale, t, mood, pose_r, -1, 1.2, bend_amount=bend_r)

            if has_chickens:
                chk_x = _lerp(980, 760, walk_travel) if len(human_chars) <= 1 else _lerp(160, 880, walk_travel)
                draw_character(draw, "Chickens", chk_x, ground_y + 42, 0.96, t, mood, "walk", -1, 2.2)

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
        print(f"[PARABLE DIRECTOR] Exported 1080x1920 continuous-motion parable video: {output_mp4}")
