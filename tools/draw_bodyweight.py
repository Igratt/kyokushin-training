"""Bodyweight exercise pictures (2026-12-06):
- two panels with the day colour and number: public/assets/KD_<day><n>[v].webp (make_bodyweight.py renumbers copies)
- the warm-up W_ball_squeeze.webp and the cool-down stretches S_hang, S_eagle, S_biceps, S_bridge, S_frog (one panel)

Usage:  py tools/draw_bodyweight.py [name ...]     (no names = all; a name is the file name without .webp, e.g. KD_A1 S_hang)

Nothing imports this module (draw_more and draw_stretches once had a circular import).
"""
import math
import sys

from PIL import Image

import draw_hips as dh
import draw_stretches as ds
from draw_core import ACC
from draw_exercises import (FAR, GAP, H, NEAR, PANEL_W, R_HAND, S, TORSO, W, W_FOOT, W_FORE, W_NECK, W_SHIN, W_THIGH,
                            W_UPPER, Pic, centered, go, lying_base, side_figure)
from draw_variants import (BAND, CX, EQUIP, EQUIP_HI, along, band, ellipse, front, joint, post, rect, side,
                           standing_view)

BALL_LIGHT, BALL_EDGE = (253, 226, 150), (190, 146, 62)
TEAL = ds.TEAL
NAVY_LINE = (11, 16, 32)   # outline between overlapping limbs (the picture background colour)


# ------------------------------------------------------------------ helpers
def box(pic, x0, x1, top, floor=300):
    """A plain box or chair seat standing on the floor."""
    rect(pic, x0, top, x1, floor, EQUIP)
    pic.capsule((x0 + 1.5, top + 1.5), (x1 - 1.5, top + 1.5), 3, EQUIP_HI)


def mirror_panel(pic, i):
    """Flips panel i left to right (the panel background is the same on both sides)."""
    x0 = (0 if i == 0 else PANEL_W + GAP) * S
    area = (x0, 0, x0 + PANEL_W * S, H * S)
    pic.img.paste(pic.img.crop(area).transpose(Image.FLIP_LEFT_RIGHT), area[:2])


def arm(pic, sh, elbow, hand, col=NEAR):
    pic.capsule(sh, elbow, W_UPPER + 1, col)
    pic.capsule(elbow, hand, W_FORE + 1, col)
    pic.dot(hand, R_HAND + 0.5, col)


def body_front(pic, l_hip, r_hip, l_sh, r_sh, head, legs=(), feet=True):
    """front() from draw_variants without the arms. legs: (hip, knee, ankle, side) per leg, side -1 = viewer's left."""
    for hip, k, an, sd in legs:
        pic.capsule(hip, k, W_THIGH + 1, FAR)
        pic.capsule(k, an, W_SHIN + 1, FAR)
        if feet:
            pic.capsule((an[0] - sd * 2, an[1] + 4), (an[0] + sd * 11, an[1] + 4), W_FOOT + 1, FAR)
    pic.capsule(l_hip, r_hip, 20, FAR)
    pic.poly([(l_hip[0] - 4, l_hip[1] + 2), (r_hip[0] + 4, r_hip[1] + 2), (r_sh[0] + 2, r_sh[1]), (l_sh[0] - 2, l_sh[1])], TORSO)
    pic.dot(l_sh, 9.5, TORSO)
    pic.dot(r_sh, 9.5, TORSO)
    neck = ((l_sh[0] + r_sh[0]) / 2, (l_sh[1] + r_sh[1]) / 2 - 4)
    pic.capsule(neck, head, W_NECK, TORSO)
    pic.dot(head, 13, NEAR)


def bar_frame(pic, y=66):
    for x in (24, 231):
        pic.capsule((x, y), (x, 300), 6, EQUIP)
    pic.capsule((24, y), (231, y), 6, EQUIP_HI)


# ------------------------------------------------------------------ A day
def k_a1():
    """Archer pull-up from the front: a wide grip, then pulled up to the left hand, the right arm almost straight."""
    pic, acc = Pic(), ACC["A"]
    hands = (CX - 64, 68), (CX + 64, 68)
    for i in range(2):
        standing_view(pic, i, 1.1)
        bar_frame(pic)
        if i == 0:
            front(pic, (CX - 12, 165), (CX + 12, 165), (CX - 28, 111), (CX + 28, 111), (CX, 91), (CX - 9, 251), (CX + 9, 251),
                  hands[0], hands[1], l_knee=(-3, 0), r_knee=(3, 0), l_elbow=(-6, 2), r_elbow=(6, 2))
        else:   # body tilted 15 degrees towards the left hand, left elbow down and out, head by that hand
            front(pic, (112, 134.5), (135.2, 128.3), (84, 86), (135.2, 72.3), (96, 58), (118, 220), (136, 215),
                  hands[0], hands[1], l_knee=(-3, 0), r_knee=(3, 0), l_elbow=(-20, 12), r_elbow=(0, 5))
            pic.arrow((46, 196), (34, 158), (42, 122), acc)
        pic.caption("2 · Trauki prie vienos rankos" if i else "1 · Platus suėmimas")
    pic.badge(1)
    pic.save("KD_A1.webp")


def pike_joints(down):
    """Pike push-up with the toes on a 45 cm box, facing left. Down: the body pivots round the toes (straight legs),
    the head comes to the floor a little in front of the hands, the elbows bend backwards."""
    hand, ankle = (86, 294.5), (169.2, 234)
    if down:
        head = (72, 284.5)
        phi = min((math.radians(a / 10) for a in range(300)),
                  key=lambda p: abs(math.dist((head[0] + 74 * math.sin(p), head[1] - 74 * math.cos(p)), ankle) - 87.6))
        hip = (head[0] + 74 * math.sin(phi), head[1] - 74 * math.cos(phi))
        sh = along(hip, head, 54)
    else:
        sh = (89, 238.6)
        hip, head = go(sh, 82, 54), go(sh, 262, 20)
    n_knee, n_ankle = joint(hip, ankle, 44, 44, (0, -6))
    f_knee, f_ankle = joint(hip, (ankle[0] + 3, ankle[1] + 1), 44, 44, (0, -6))
    f_sh = (sh[0] + 2, sh[1] + 1)
    n_elbow, n_hand = joint(sh, hand, 30, 27, (14, -8))
    f_elbow, f_hand = joint(f_sh, (hand[0] + 5, hand[1]), 30, 27, (14, -8))
    return dict(hip=hip, sh=sh, head=head, n_knee=n_knee, n_ankle=n_ankle, n_toe=go(n_ankle, 255, 18), f_knee=f_knee,
                f_ankle=f_ankle, f_toe=go(f_ankle, 255, 18), n_elbow=n_elbow, n_hand=n_hand, f_sh=f_sh, f_elbow=f_elbow,
                f_hand=f_hand)


def k_a2():
    pic, acc = Pic(), ACC["A"]
    for i in range(2):
        pic.panel(i, 270)
        pic.view(300, 270, 1.3)
        box(pic, 150, 214, 255)
        j = pike_joints(i == 1)
        side_figure(pic, j)
        if i:
            h = j["head"]
            pic.arrow((h[0] - 26, h[1] - 46), (h[0] - 36, h[1] - 22), (h[0] - 22, h[1] - 4), acc)
        pic.caption("2 · Galva tarp rankų žemyn" if i else "1 · Kojos ant kėdės")
    pic.badge(2)
    pic.save("KD_A2.webp")


def k_a2v():
    """Wall handstand, back to the wall: 1 the kick-up (near leg straight towards the wall, far leg bent),
    2 the hold, a straight line from the hands to the heels."""
    pic, acc = Pic(), ACC["A"]
    hx, wall, k = 142, 165, 1.1
    right = CX + (PANEL_W - CX) / k   # the panel edge in design units
    for i in range(2):
        standing_view(pic, i, k)
        rect(pic, wall, -40, right, 300, EQUIP)
        pic.capsule((wall, -40), (wall, 300), 2.5, EQUIP_HI)
        if i == 0:
            sh = (144, 238.5)
            hip = go(sh, 100, 54)
            f_knee = go(hip, 200, 44)
            f_ankle = go(f_knee, 255, 44)
            j = dict(hip=hip, sh=sh, head=(145, 258.5), n_knee=go(hip, 75, 44), n_ankle=go(hip, 75, 88),
                     f_knee=f_knee, f_ankle=f_ankle, f_toe=go(f_ankle, 235, 15))
            j["n_toe"] = go(j["n_ankle"], 80, 16)
        else:
            u = 90 - math.degrees(math.atan2(17, 198.5))   # hands 23 from the wall, heels touching it
            sh = go((hx, 294.5), u, 56)
            hip = go(sh, u, 54)
            j = dict(hip=hip, sh=sh, head=go(sh, u + 180, 20), n_knee=go(hip, u, 44), n_ankle=go(hip, u, 88))
            j["n_toe"] = go(j["n_ankle"], u, 16)
            j["f_knee"] = (j["n_knee"][0] - 2, j["n_knee"][1] + 1)
            j["f_ankle"] = (j["n_ankle"][0] - 2.5, j["n_ankle"][1] + 1.5)
            j["f_toe"] = go(j["f_ankle"], u, 16)
        j["f_sh"] = (j["sh"][0] + 2, j["sh"][1] + 1)
        j["n_hand"], j["f_hand"] = (hx, 294.5), (hx + 4, 294.5)
        j["n_elbow"], j["f_elbow"] = along(j["sh"], j["n_hand"], 30), along(j["f_sh"], j["f_hand"], 30)
        side_figure(pic, j)
        if i == 0:
            pic.arrow((104, 126), (112, 66), (148, 62), acc)
        else:
            ux, uy = math.cos(math.radians(u)), -math.sin(math.radians(u))
            nx, ny = uy, -ux   # left of the body line
            a = (hx + nx * 24, 292 + ny * 24)
            b = (j["n_toe"][0] + nx * 24, j["n_toe"][1] + ny * 24)
            pic.path([a, b], acc, 2.4, dashed=True)
        pic.caption("2 · Laikyk, kūnas tiesus" if i else "1 · Rankos 20 cm nuo sienos")
    pic.badge(2)
    pic.save("KD_A2v.webp")


def k_a3():
    """Archer push-up from the front: 1 the top with a very wide grip, 2 down to the left hand, right arm straight."""
    pic, acc = Pic(), ACC["A"]
    hands = (CX - 64, 294.5), (CX + 64, 294.5)
    for i in range(2):
        pic.panel(i, 262)
        pic.view(300, 262, 1.5)
        if i == 0:
            l_sh, r_sh, head, hc, hy = (CX - 27, 252), (CX + 27, 252), (CX, 241), CX, 275
            le = along(l_sh, hands[0], 28)
        else:
            l_sh, r_sh, head, hc, hy = (CX - 46, 276), (CX + 11, 277), (CX - 20, 265), CX - 8, 287
            le = (CX - 70, 268)
        # straight legs running back to the toes: seen from the front they are short and end on the floor
        legs = [((hc + sd * 11, hy), ((hc + sd * 11 + CX + sd * 5) / 2, (hy + 296) / 2), (CX + sd * 5, 296), sd)
                for sd in (-1, 1)]
        body_front(pic, (hc - 11, hy), (hc + 11, hy), l_sh, r_sh, head, legs, feet=False)
        arm(pic, l_sh, le, hands[0])
        arm(pic, r_sh, along(r_sh, hands[1], 28), hands[1])
        if i:
            pic.arrow((CX + 6, 204), (CX - 22, 208), (CX - 26, 238), acc)
        else:
            pic.label("IŠ PRIEKIO")
        pic.caption("2 · Žemyn prie vienos rankos" if i else "1 · Rankos labai plačiai")
    pic.badge(3)
    pic.save("KD_A3.webp")


def face_pull_joints(pulled):
    hip = (150, 204)
    sh = go(hip, 90, 54)
    if pulled:   # hands by the ears, elbows high and behind the body
        n_hand, f_hand, elbow = (151, 131), (154, 132), (10, -12)
    else:
        n_hand, f_hand, elbow = go(sh, 160, 56), go((sh[0] + 3, sh[1] + 2), 160, 56), (0, 3)
    return side(hip, (138, 292), (162, 292), n_hand, f_hand, head_ang=92, knee=(-6, 0), elbow=elbow,
                n_toe=190, f_toe=190, f_sh_off=(3, 2))


def k_a4():
    pic, acc = Pic(), ACC["A"]
    knot = (32, 131)
    for i in range(2):
        standing_view(pic, i, 1.2)
        post(pic, 30, 96)
        j = face_pull_joints(i == 1)
        band(pic, [knot, j["f_hand"]])
        side_figure(pic, j)
        band(pic, [knot, j["n_hand"]])
        pic.dot(j["n_hand"], R_HAND, NEAR)
        pic.dot(knot, 4.5, BAND)
        if i:
            e = j["n_elbow"]
            pic.arrow((e[0] - 10, e[1] - 24), (e[0] + 4, e[1] - 32), (e[0] + 22, e[1] - 20), acc)
        pic.caption("2 · Trauk prie veido" if i else "1 · Guma veido aukštyje")
    pic.badge(4)
    pic.save("KD_A4.webp")


# ------------------------------------------------------------------ B day
def apex(a, b, r):
    """The upper of the two points that are r from both a and b (a joint between two known ends)."""
    d = math.dist(a, b)
    h = math.sqrt(max(r * r - d * d / 4, 0.0))
    mx, my, ux, uy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (b[0] - a[0]) / d, (b[1] - a[1]) / d
    return min((mx + uy * h, my - ux * h), (mx - uy * h, my + ux * h), key=lambda p: p[1])


def pistol_joints(down):
    n_ankle = (155, 292)
    if down:   # shin 38 degrees forward, hip below the knee, free leg straight forward, torso leaning forward
        n_knee = go(n_ankle, 128, 44)
        hip = go(n_knee, -10, 44)
        sh = go(hip, 125, 54)
        head = go(sh, 118, 20)
        f_knee, f_ankle = go(hip, 180, 44), go(hip, 180, 88)
        f_toe = go(f_ankle, 95, 16)
        n_hand = go(sh, 182, 56)
    else:
        hip = (157, 205)
        n_knee, n_ankle = joint(hip, n_ankle, 44, 44, (-4, 0))
        sh = go(hip, 92, 54)
        head = go(sh, 92, 20)
        f_knee, f_ankle = joint(hip, (133, 276), 44, 44, (-10, 0))
        f_toe = go(f_ankle, 175, 18)
        n_hand = go(sh, 178, 56)
    f_sh = (sh[0] + 3, sh[1] + 2)
    f_hand = (n_hand[0] + 3, n_hand[1] + 2)
    return dict(hip=hip, sh=sh, head=head, n_knee=n_knee, n_ankle=n_ankle, n_toe=go(n_ankle, 190, 20), f_knee=f_knee,
                f_ankle=f_ankle, f_toe=f_toe, n_elbow=along(sh, n_hand, 30), n_hand=n_hand, f_sh=f_sh,
                f_elbow=along(f_sh, f_hand, 30), f_hand=f_hand)


def k_b1():
    pic, acc = Pic(), ACC["B"]
    for i in range(2):
        standing_view(pic, i, 1.15)
        j = pistol_joints(i == 1)
        side_figure(pic, j)
        if i:
            h = j["hip"]
            pic.arrow((h[0] + 22, h[1] - 70), (h[0] + 32, h[1] - 42), (h[0] + 22, h[1] - 14), acc)
        pic.caption("2 · Žemyn, kita koja tiesi" if i else "1 · Ant vienos kojos")
    pic.badge(1)
    pic.save("KD_B1.webp")


def shrimp_joints(down):
    """Shrimp squat. The held leg is the near one (both captions are about it): its foot is held up behind by the
    near hand (at the toes); the far leg stands, the far arm reaches forward."""
    s_ankle = (150, 292)
    if down:   # the back knee rests on the pad; the hip is a thigh length from both knees
        s_knee, b_knee = go(s_ankle, 125, 44), (172, 284)
        hip = apex(s_knee, b_knee, 44)
        sh = go(hip, 125, 54)
        b_ankle = go(b_knee, 84, 44)
    else:
        hip = (152, 205)
        s_knee, s_ankle = joint(hip, s_ankle, 44, 44, (-4, 0))
        sh = go(hip, 92, 54)
        b_knee = go(hip, -85, 44)
        b_ankle = go(b_knee, 80, 44)
    b_toe = go(b_ankle, 75, 16)
    n_elbow, n_hand = joint(sh, (b_toe[0] - 1, b_toe[1] + 2), 30, 27, (6, -6))
    f_sh = (sh[0] - 2, sh[1] + 1)
    f_hand = go(f_sh, 176, 56)
    return dict(hip=hip, sh=sh, head=go(sh, 112 if down else 92, 20), f_knee=s_knee, f_ankle=s_ankle,
                f_toe=go(s_ankle, 190, 20), n_knee=b_knee, n_ankle=b_ankle, n_toe=b_toe, n_elbow=n_elbow,
                n_hand=n_hand, f_sh=f_sh, f_elbow=along(f_sh, f_hand, 30), f_hand=f_hand)


def k_b1v():
    pic, acc = Pic(), ACC["B"]
    for i in range(2):
        standing_view(pic, i, 1.15)
        pic.capsule((161, 295.5), (185, 295.5), 9, EQUIP_HI)   # small pad under the back knee
        j = shrimp_joints(i == 1)
        side_figure(pic, j)
        if i:
            k = j["n_knee"]
            pic.arrow((k[0] + 28, k[1] - 46), (k[0] + 36, k[1] - 22), (k[0] + 22, k[1] - 4), acc)
        pic.caption("2 · Kelias liečia žemę" if i else "1 · Laikai pėdą už nugaros")
    pic.badge(1)
    pic.save("KD_B1v.webp")


def nordic_joints(lean):
    """Kneeling, a straight line from the knees to the head at `lean` degrees above the floor (90 = upright)."""
    knee, a = (140, 286), 180 - lean
    hip = go(knee, a, 44)
    sh = go(hip, a, 54)
    f_sh = (sh[0] + 3, sh[1] + 1)
    if lean > 80:   # hands ready in front of the chest
        n_elbow, n_hand = joint(sh, (sh[0] - 18, sh[1] + 10), 30, 27, (8, 14))
        f_elbow, f_hand = joint(f_sh, (sh[0] - 15, sh[1] + 11), 30, 27, (8, 14))
    else:           # hands ready to catch, near the floor in front of the head
        n_elbow, n_hand = joint(sh, (44, 274), 30, 27, (10, 4))
        f_elbow, f_hand = joint(f_sh, (48, 275), 30, 27, (10, 4))
    n_ankle, f_ankle = (184, 288), (186, 289)
    return dict(hip=hip, sh=sh, head=go(sh, a, 20), n_knee=knee, n_ankle=n_ankle, n_toe=go(n_ankle, -15, 16),
                f_knee=(142, 287), f_ankle=f_ankle, f_toe=go(f_ankle, -15, 16), n_elbow=n_elbow, n_hand=n_hand,
                f_sh=f_sh, f_elbow=f_elbow, f_hand=f_hand)


def k_b2():
    pic, acc = Pic(), ACC["B"]
    k = 1.1
    right = CX + (PANEL_W - CX) / k
    for i in range(2):
        standing_view(pic, i, k)
        rect(pic, right - 16, 196, right, 281, EQUIP)                    # sofa back
        rect(pic, 176, 238, right, 281, EQUIP)                           # seat frame: the heels go under its edge
        pic.capsule((179, 233), (right - 18, 233), 10, EQUIP_HI)         # cushion
        pic.capsule((right - 12, 281), (right - 12, 300), 6, EQUIP)      # leg
        pic.capsule((126, 295.5), (170, 295.5), 9, EQUIP_HI)             # soft pad under the knees
        side_figure(pic, nordic_joints(35 if i else 90))
        if i:
            kn = (140, 286)
            pic.arrow(go(kn, 98, 140), go(kn, 116, 147.2), go(kn, 134, 140), acc)
        pic.caption("2 · Lėtai žemyn, kūnas tiesus" if i else "1 · Kulnai po sofa")
    pic.badge(2)
    pic.save("KD_B2.webp")


# ------------------------------------------------------------------ C day
def lsit_joints(up):
    """Hanging from a bar seen end-on, facing left. Up: legs straight forward at hip height, the hips drift back
    under the bar so the torso leans back about 15 degrees."""
    hand = (150, 62)
    if up:
        sh = (152, 118.3)
        hip = go(sh, -75, 54)
        n_knee, n_ankle = go(hip, 180, 44), go(hip, 180, 88)
        n_toe = go(n_ankle, 178, 15)
        f_knee, f_ankle = (n_knee[0], n_knee[1] + 3), (n_ankle[0], n_ankle[1] + 3)
        f_toe, head = go(f_ankle, 178, 15), go(sh, 116, 20)
    else:
        sh = (151, 118.5)
        hip = go(sh, -88, 54)
        n_knee, n_ankle = go(hip, -89, 44), go(hip, -89, 88)
        n_toe = go(n_ankle, -100, 15)
        f_knee, f_ankle = (n_knee[0] + 2, n_knee[1] + 1), (n_ankle[0] + 2, n_ankle[1] + 1)
        f_toe, head = go(f_ankle, -100, 15), go(sh, 112, 20)
    f_sh = (sh[0] + 2, sh[1] + 1)
    f_hand = (hand[0] + 2, hand[1] + 1)
    return dict(hip=hip, sh=sh, head=head, n_knee=n_knee, n_ankle=n_ankle, n_toe=n_toe, f_knee=f_knee, f_ankle=f_ankle,
                f_toe=f_toe, n_elbow=along(sh, hand, 30), n_hand=hand, f_sh=f_sh, f_elbow=along(f_sh, f_hand, 30),
                f_hand=f_hand)


def k_c4():
    pic, acc = Pic(), ACC["C"]
    for i in range(2):
        standing_view(pic, i, 1.1)
        pic.capsule((150, 56), (236, 56), 7, EQUIP)       # beam and post holding the bar
        pic.capsule((236, 56), (236, 300), 7, EQUIP)
        pic.dot((150, 60), 6.5, EQUIP_HI)                 # the bar seen end-on
        j = lsit_joints(i == 1)
        side_figure(pic, j)
        if i:
            a = j["n_ankle"]
            pic.arrow((a[0] + 4, a[1] + 70), (a[0] - 12, a[1] + 40), (a[0] - 2, a[1] + 14), acc)
        pic.caption("2 · Kojos tiesios į priekį" if i else "1 · Kabai, pečiai įtempti")
    pic.badge(4)
    pic.save("KD_C4.webp")


def hollow_joints(straight):
    if straight:   # banana: shoulder blades and straight legs off the floor, arms overhead, lower back down
        j = lying_base(26)
        hip = j["hip"]
        n_ankle = (hip[0] + math.sqrt(88 ** 2 - 19 ** 2), 260)
        f_ankle = (n_ankle[0] - 1, n_ankle[1] + 1.5)
        j.update(n_knee=along(hip, n_ankle, 44), n_ankle=n_ankle, n_toe=go(n_ankle, 10, 15),
                 f_knee=along(hip, f_ankle, 44), f_ankle=f_ankle, f_toe=go(f_ankle, 10, 15))
        arm_ang = (172, 174)
    else:          # easier: knees pulled up, shins parallel to the floor, arms reaching to the knees
        j = lying_base(25)
        n_knee = go(j["hip"], 100, 44)
        n_ankle = (n_knee[0] + 44, n_knee[1])
        f_knee, f_ankle = (n_knee[0] + 3, n_knee[1] + 1.5), (n_ankle[0] + 3, n_ankle[1] + 1.5)
        j.update(n_knee=n_knee, n_ankle=n_ankle, n_toe=go(n_ankle, 50, 15), f_knee=f_knee, f_ankle=f_ankle,
                 f_toe=go(f_ankle, 50, 15))
        arm_ang = (18, 21)
    sh = j["sh"]
    f_sh = (sh[0] + 1, sh[1] - 1)
    n_hand, f_hand = go(sh, arm_ang[0], 56), go(f_sh, arm_ang[1], 56)
    j.update(f_sh=f_sh, n_elbow=along(sh, n_hand, 30), n_hand=n_hand, f_elbow=along(f_sh, f_hand, 30), f_hand=f_hand)
    return centered(j)


def k_c4v():
    pic = Pic()
    for i in range(2):
        pic.panel(i, 262)
        pic.view(292, 262, 1.1)
        side_figure(pic, hollow_joints(i == 1))
        pic.caption("2 · Rankos ir kojos tiesios" if i else "1 · Lengviau: keliai sulenkti")
    pic.badge(4)
    pic.save("KD_C4v.webp")


# ------------------------------------------------------------------ D day
def ball_squeeze_joints(target):
    """On the back, head left, knees bent 90 degrees, feet flat, arms along the body."""
    j = lying_base(0)
    n_ankle = (211.7, 287)
    n_knee = apex(j["hip"], n_ankle, 44)
    sh = j["sh"]
    j.update(n_knee=n_knee, n_ankle=n_ankle, n_toe=(n_ankle[0] + 20, 288.5), f_knee=(n_knee[0] - 5.5, n_knee[1] + 1.5),
             f_ankle=(n_ankle[0] - 7, 287), f_toe=(n_ankle[0] + 13, 288.5), n_elbow=(sh[0] + 29, 285.5),
             n_hand=(sh[0] + 55, 288), f_elbow=(sh[0] + 27, 284.5), f_hand=(sh[0] + 52, 287))
    return centered(j, target)


def squeeze(pic, j, squeezed, col):
    """The ball between the knees (drawn over the far leg, under the near leg) and, when squeezed, arrows at it."""
    k = j["n_knee"]
    c = (k[0], k[1] - 3)   # centred just above the near knee so it shows round it
    rx, ry = (11.5, 17) if squeezed else (15, 15)
    ellipse(pic, c, rx + 1.3, ry + 1.3, BALL_EDGE)
    ellipse(pic, c, rx, ry, BALL_LIGHT)
    pic.capsule(j["hip"], j["n_knee"], W_THIGH, NEAR)
    pic.capsule(j["n_knee"], j["n_ankle"], W_SHIN, NEAR)
    pic.capsule(j["n_ankle"], j["n_toe"], W_FOOT, NEAR)
    pic.capsule(j["n_elbow"], j["n_hand"], W_FORE, NEAR)
    pic.dot(j["n_hand"], R_HAND, NEAR)
    if squeezed:
        y = k[1] - 9   # above the knee, clear of the thigh and the shin
        for sd in (-1, 1):
            pic.arrow((c[0] + sd * 44, y - 6), (c[0] + sd * 32, y - 1), (c[0] + sd * (rx + 5), y), col, 3)


def k_d2v():
    pic, acc = Pic(), ACC["D"]
    for i in range(2):
        pic.panel(i, 262)
        pic.view(292, 262, 1.4)
        j = ball_squeeze_joints(PANEL_W / 2)
        side_figure(pic, j)
        squeeze(pic, j, i == 1, acc)
        pic.caption("2 · Spausk 5 s iš visų jėgų" if i else "1 · Kamuolys tarp kelių")
    pic.badge(2)
    pic.save("KD_D2v.webp")


def w_ball_squeeze():
    pic = Pic()
    pic.full(266)
    pic.view(292, 266, 1.7)
    j = ball_squeeze_joints(W / 2)
    side_figure(pic, j)
    squeeze(pic, j, True, TEAL)
    dh.finish(pic, "Spausk 5 s, atleisk 5 s", "ball_squeeze")


def k_d3():
    """Cossack squat without the kettlebell, from the front. draw_hips.cossack_bottom is deep on the viewer's left
    (the figure's right) leg, so panel 1 is that drawing mirrored."""
    pic, acc = Pic(), ACC["D"]
    for i in range(2):
        standing_view(pic, i, 1.25)
        dh.cossack_bottom(pic, CX - 3.5)
        if i == 0:
            mirror_panel(pic, 0)
        else:
            pic.arrow((CX + 58, 172), (CX + 2, 140), (CX - 56, 168), acc)
        pic.caption("2 · Pereini į kitą pusę" if i else "1 · Ant kairės, dešinė tiesi")
    pic.badge(3)
    pic.save("KD_D3.webp")


# ------------------------------------------------------------------ cool-down stretches (one pose, TEMPIMAS chip)
FX = W / 2


def s_hang():
    """Dead hang from the front: arms straight, shoulders up by the ears, feet off the floor."""
    pic = Pic()
    ds.standing(pic, 1.1)
    c = FX
    for x in (c - 112, c + 112):
        pic.capsule((x, 60), (x, 300), 7, EQUIP)
    pic.capsule((c - 112, 60), (c + 112, 60), 7, EQUIP_HI)
    front(pic, (c - 12, 172), (c + 12, 172), (c - 30, 118), (c + 30, 118), (c, 110), (c - 8, 258), (c + 8, 258),
          (c - 36, 62), (c + 36, 62), l_knee=(-3, 0), r_knee=(3, 0), l_elbow=(-4, 0), r_elbow=(4, 0))
    pic.arrow((c + 66, 168), (c + 74, 204), (c + 66, 240), TEAL)
    ds.finish(pic, "Kabėk atsipalaidavęs", "hang")


def s_eagle():
    """Eagle arms from the front: upper arms crossed at shoulder height, the right elbow (viewer's) resting on the left
    one, forearms twisted round each other, palms together in front of the face. The arm underneath is darker."""
    pic = Pic()
    ds.standing(pic, 1.45)
    c = FX
    l_sh, r_sh = (c - 28, 152), (c + 28, 152)
    legs = [((c + sd * 12, 206), (c + sd * 13, 249), (c + sd * 14, 292), sd) for sd in (-1, 1)]
    body_front(pic, (c - 12, 206), (c + 12, 206), l_sh, r_sh, (c, 132), legs)
    # each arm gets a dark outline so the crossing upper arms and the twisted forearms stay apart
    for (sh, el, ha), col in ((((c - 28, 152), (c, 160), (c - 9, 133)), FAR), (((c + 28, 152), (c - 3, 154), (c + 4, 129)), NEAR)):
        pic.capsule(sh, el, W_UPPER + 3.5, NAVY_LINE)
        pic.capsule(el, ha, W_FORE + 3.5, NAVY_LINE)
        pic.dot(ha, R_HAND + 2, NAVY_LINE)
        arm(pic, sh, el, ha, col)
    pic.arrow((c, 200), (c + 3, 188), (c, 174), TEAL, 3)
    ds.finish(pic, "Alkūnės viena ant kitos", "eagle")


def s_biceps():
    """From the front, a wall on the right: the right arm (viewer's) straight out at shoulder height, palm flat on the
    wall; the chest turns away from the wall (arrow)."""
    pic = Pic()
    ds.standing(pic, 1.2)
    c = FX - 24
    wall = c + 88
    rect(pic, wall, -40, wall + 22, 300, EQUIP)
    pic.capsule((wall, -40), (wall, 300), 2.5, EQUIP_HI)
    front(pic, (c - 10, 206), (c + 12, 206), (c - 22, 154), (c + 26, 152), (c - 3, 132), (c - 16, 292), (c + 14, 292),
          (c - 30, 232), (wall - 6, 152), l_elbow=(-6, 0), r_elbow=(0, 3))
    pic.capsule((wall - 4, 145), (wall - 4, 161), 7, NEAR)   # palm flat on the wall, thumb down
    dh.arc_arrow(pic, (c, 192), 40, 10, -15, -165, TEAL)
    ds.finish(pic, "Ranka atgal, delnas į sieną", "biceps")


def s_bridge():
    """Full bridge, head left: straight arms, head hanging between them, the back arched, hips high, feet flat."""
    pic = Pic()
    ds.standing(pic, 1.6)
    hx = FX - 52
    sh = (hx + 10, 239)
    mid = go(sh, 48, 28)
    hip = go(mid, 5, 28)   # the hips are the top of the arch
    n_hand, f_hand = (hx, 294.5), (hx + 4, 294.5)
    n_ankle, f_ankle = (hx + 88, 292), (hx + 92, 292)
    n_knee, _ = joint(hip, n_ankle, 44, 44, (8, -20))
    f_knee, _ = joint(hip, f_ankle, 44, 44, (8, -20))
    f_sh = (sh[0] + 2, sh[1] - 1)
    side_figure(pic, dict(hip=hip, mid=mid, sh=sh, head=go(sh, 250, 20), n_knee=n_knee, n_ankle=n_ankle,
                          n_toe=(n_ankle[0] + 20, 295.5), f_knee=f_knee, f_ankle=f_ankle, f_toe=(f_ankle[0] + 20, 295.5),
                          n_elbow=along(sh, n_hand, 30), n_hand=n_hand, f_sh=f_sh, f_elbow=along(f_sh, f_hand, 30),
                          f_hand=f_hand))
    pic.arrow((hip[0] - 8, 286), (hip[0] - 14, 264), (hip[0] - 8, 242), TEAL)
    ds.finish(pic, "Tiltas: klubai aukštyn", "bridge")


def s_frog():
    """Frog stretch seen from above (the whole picture is floor), head left: on the forearms, thighs straight out to
    the sides, knees bent 90 degrees so the shins point back, feet turned out, hips back in line with the knees."""
    pic = Pic()
    pic.full(0)
    pic.view(160, 160, 1.25)
    px, y0 = 281, 160
    for sd in (-1, 1):
        pic.capsule((px - 68, y0 + sd * 30), (px - 102, y0 + sd * 24), 12, NEAR)       # forearm on the floor
        pic.dot((px - 102, y0 + sd * 24), 7, NEAR)
        pic.capsule((px, y0 + sd * 15), (px + 2, y0 + sd * 70), 19, NEAR)           # thigh out to the side
        pic.capsule((px + 2, y0 + sd * 70), (px + 56, y0 + sd * 70), 15, NEAR)      # shin pointing back
        pic.capsule((px + 56, y0 + sd * 70), (px + 58, y0 + sd * 92), 9, NEAR)      # foot turned out
    pic.poly([(px + 4, y0 - 18), (px + 4, y0 + 18), (px - 66, y0 + 32), (px - 66, y0 - 32)], TORSO)
    pic.capsule((px, y0 - 15), (px, y0 + 15), 28, TORSO)
    for sd in (-1, 1):
        pic.dot((px - 66, y0 + sd * 30), 12, TORSO)
    pic.dot((px - 92, y0), 16, NEAR)
    pic.arrow((px + 14, y0), (px + 30, y0 - 3), (px + 46, y0), TEAL)
    pic.label("IŠ VIRŠAUS")
    ds.finish(pic, "Keliai plačiai, klubai atgal", "frog")


ALL = {"KD_A1": k_a1, "KD_A2": k_a2, "KD_A2v": k_a2v, "KD_A3": k_a3, "KD_A4": k_a4, "KD_B1": k_b1, "KD_B1v": k_b1v, "KD_B2": k_b2,
       "KD_C4": k_c4, "KD_C4v": k_c4v, "KD_D2v": k_d2v, "W_ball_squeeze": w_ball_squeeze, "KD_D3": k_d3,
       "S_hang": s_hang, "S_eagle": s_eagle, "S_biceps": s_biceps, "S_bridge": s_bridge, "S_frog": s_frog}

if __name__ == "__main__":
    for name in sys.argv[1:] or list(ALL):
        ALL[name]()
