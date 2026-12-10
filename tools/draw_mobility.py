"""Hip and pelvis mobility pictures (2026-12-10, his ask: very tight hips and pelvis, he could not sit upright in the
karate hurdler straddle, the left side is worse):
- cool-down stretches, one pose with the TEMPIMAS chip: S_half_saddle, S_ir_9090, S_hurdler (add_stretches.PELVIS);
  each shows the side he starts with (the left leg folded / behind)
- Prisoner Jump Squat, two panels, corner number 1: C_1v2.webp (the second variant picture of the mix's C1; the other
  programs get renumbered copies from their make_*.py scripts)

Usage:  py tools/draw_mobility.py [name ...]     (no names = all; a name is the file name without .webp, e.g. S_hurdler)

Helpers come from draw_bodyweight.py; nothing imports this module.
"""
import math
import sys

from draw_bodyweight import (ACC, BALL_EDGE, BALL_LIGHT, CX, FAR, FX, NAVY_LINE, NEAR, R_HAND, TEAL, TORSO, W_FOOT, W_FORE,
                             W_NECK, W_SHIN, W_THIGH, W_UPPER, Pic, arm, body_front, centered, ds, ellipse, go,
                             side_figure, standing_view)
from draw_exercises import R_HEAD, W_TORSO
from draw_variants import SHADOW, limb

SHADE = (174, 185, 214)   # a near limb lying under another one (the folded shin)


def mirror(j, cx):
    """The pose flipped left to right round x = cx: a figure seen from its right side becomes one seen from its left."""
    return {k: (2 * cx - v[0], v[1]) if isinstance(v, tuple) else v for k, v in j.items()}


# ------------------------------------------------------------------ Prisoner Jump Squat (front view)
def prisoner_body(pic, hip_y, sh_y, head_y, legs, feet=True):
    """Front view, fingers laced on the back of the head: elbows wide at ear height, the hands hidden behind the head."""
    c = CX
    for sd in (-1, 1):
        arm(pic, (c + sd * 28, sh_y), (c + sd * 45, head_y - 3), (c + sd * 17, head_y - 7))
    pic.dot((c, head_y), 15, NAVY_LINE)   # a thin dark ring keeps the head in front of the hands
    body_front(pic, (c - 12, hip_y), (c + 12, hip_y), (c - 28, sh_y), (c + 28, sh_y), (c, head_y), legs, feet)


def prisoner_jump():
    pic, acc = Pic(), ACC["C"]
    c = CX
    for i in range(2):
        standing_view(pic, i, 1.2)
        if i == 0:   # deep squat: thighs level (they point at the viewer, so they look short), knees out over the toes
            hip_y = 258
            legs = [((c + sd * 12, hip_y), (c + sd * 40, 254), (c + sd * 24, 292), sd) for sd in (-1, 1)]
            prisoner_body(pic, hip_y, 210, 190, legs)
            pic.caption("1 · Rankos ant pakaušio, pritūpk")
        else:        # in the air: legs straight, toes pointing down, hands still on the head
            up = 32
            ellipse(pic, (c, 300), 30, 4, SHADOW)
            legs = [((c + sd * 12, 206 - up), (c + sd * 13, 248 - up), (c + sd * 14, 290 - up), sd) for sd in (-1, 1)]
            prisoner_body(pic, 206 - up, 152 - up, 132 - up, legs, feet=False)
            for sd in (-1, 1):
                pic.capsule((c + sd * 14, 293 - up), (c + sd * 17, 304 - up), W_FOOT + 1, FAR)
            pic.arrow((c + 74, 292), (c + 82, 252), (c + 74, 212), acc)
            pic.caption("2 · Sprogstamai šok aukštyn")
    pic.badge(1)
    pic.save("C_1v2.webp")


# ------------------------------------------------------------------ cool-down stretches
def s_half_saddle():
    """From the side, facing left so the near leg is the left one: the right leg straight forward, toes up; the left
    folded back, knee on the floor, the shin under the thigh and the foot beside the hip, toes pointing back; leaning
    back on straight arms."""
    pic = Pic()
    ds.low(pic, 1.5, 262)
    hip = (200, 280)
    sh = go(hip, 125, 54)
    n_elbow, n_hand = limb(sh, (143, 292), 30, 27, (148, 262))
    f_sh = (sh[0] - 3, sh[1] + 1)
    f_elbow, f_hand = limb(f_sh, (150, 293), 30, 27, (152, 264))
    j = dict(hip=hip, sh=sh, head=go(sh, 105, 20),
             n_knee=(243, 291), n_ankle=(202, 296), n_toe=(178, 297.5),          # folded: the shin back under the thigh
             f_knee=(244, 290), f_ankle=(288, 291), f_toe=go((288, 291), 85, 16),
             n_elbow=n_elbow, n_hand=n_hand, f_sh=f_sh, f_elbow=f_elbow, f_hand=f_hand)
    j = mirror(centered(j, FX), FX)
    side_figure(pic, j)
    # the folded shin and foot a shade darker under the thigh, so the two show apart
    pic.capsule(j["n_knee"], j["n_ankle"], W_SHIN, SHADE)
    pic.capsule(j["n_ankle"], j["n_toe"], W_FOOT, SHADE)
    pic.capsule(j["hip"], j["n_knee"], W_THIGH, NEAR)
    s = j["sh"]
    pic.arrow((s[0] - 10, s[1] - 36), (s[0] + 20, s[1] - 46), (s[0] + 40, s[1] - 24), TEAL)
    ds.finish(pic, "Pėda prie klubo, lėtai lenkis atgal", "half_saddle")


def s_ir_9090():
    """90/90 from the front like W_9090: the front leg across in front, the back leg (on the right, the left leg he
    starts with) to the side with the shin pointing back. The torso turns to the back leg and leans over it (seen from
    the side), straight arms to the floor either side of the back thigh, and the back hip sinks (lower than the front
    one, arrow)."""
    pic = Pic()
    ds.low(pic, 1.45, 272)
    c = FX
    l_hip, r_hip = (c - 12, 271), (c + 12, 280)
    l_knee, l_ankle = (c - 52, 291), (c - 8, 295)      # front leg: knee out left, shin across in front
    r_knee, r_ankle = (c + 56, 289), (c + 76, 281)     # back leg: thigh out right, shin pointing back
    mid = ((l_hip[0] + r_hip[0]) / 2, (l_hip[1] + r_hip[1]) / 2)
    sh = go(mid, 47, 54)
    f_sh = (sh[0] + 4, sh[1] - 2)
    f_elbow, f_hand = limb(f_sh, (c + 53, 290), 30, 27, (c + 60, 262))   # far hand on the floor behind the back thigh
    n_elbow, n_hand = limb(sh, (c + 45, 297), 30, 27, (c + 50, 268))     # near hand in front of it
    pic.capsule(f_sh, f_elbow, W_UPPER, FAR)   # the far arm first: the back thigh hides its hand
    pic.capsule(f_elbow, f_hand, W_FORE, FAR)
    pic.dot(f_hand, R_HAND, FAR)
    pic.capsule(r_hip, r_knee, W_THIGH + 1, FAR)
    pic.capsule(r_knee, r_ankle, W_SHIN + 1, FAR)
    pic.capsule((r_ankle[0], r_ankle[1] + 1), (r_ankle[0] + 12, r_ankle[1] - 3), W_FOOT + 1, FAR)
    pic.capsule(l_hip, r_hip, 20, FAR)
    pic.capsule(mid, sh, W_TORSO, TORSO)
    head = go(sh, 36, 20)
    pic.capsule(sh, head, W_NECK, TORSO)
    pic.dot(head, R_HEAD, NEAR)
    pic.capsule(sh, n_elbow, W_UPPER, NEAR)
    pic.capsule(n_elbow, n_hand, W_FORE, NEAR)
    pic.dot(n_hand, R_HAND, NEAR)
    pic.capsule(l_hip, l_knee, W_THIGH + 1, NEAR)
    pic.capsule(l_knee, l_ankle, W_SHIN + 1, NEAR)
    pic.capsule((l_ankle[0] - 2, l_ankle[1] + 1), (l_ankle[0] + 15, l_ankle[1] - 1), W_FOOT + 1, NEAR)
    pic.arrow((r_hip[0] - 3, r_hip[1] - 46), (r_hip[0] - 1, r_hip[1] - 32), (r_hip[0], r_hip[1] - 13), TEAL, 3)
    ds.finish(pic, "Pasisuk į galinę koją, klubas žemyn", "ir_9090")


def seen_from_above(p, cx, elev=35):
    """A 3-D point (x right, y up, z towards the viewer; floor y=0) seen from the front and from {elev} degrees above,
    in design coordinates (the floor under the hips at y=300)."""
    e = math.radians(elev)
    return (cx + p[0], 300 - p[1] * math.cos(e) + p[2] * math.sin(e))


def s_hurdler():
    """From the front and a little above, so the floor shows: sitting upright on a folded pillow, the right leg straight
    out to the side (left in the picture), toes up; the left leg folded back: the knee forward on the floor, the shin
    back behind the thigh, the foot beside the hip. Straight arms to the hands on the floor behind."""
    pic = Pic()
    k, floor_dst = 1.5, 266
    pic.full(floor_dst - 30 * k)   # the floor reaches back to design y=270, so the hands behind are on it
    pic.view(300, floor_dst, k)
    c = FX + 26
    P = lambda x, y, z: seen_from_above((x, y, z), c)   # noqa: E731
    # arms first: they reach back behind the pillow
    for sd, hand in ((-1, P(-44, 2, -40)), (1, P(46, 2, -42))):
        sh = P(sd * 28, 78, -2)
        pic.capsule(sh, hand, W_UPPER + 1, NEAR)
        pic.dot(hand, R_HAND + 1, NEAR)
    # folded pillow: top face, then the front face
    top = [P(-36, 12, -22), P(36, 12, -22), P(36, 12, 20), P(-36, 12, 20)]
    front = [P(-36, 12, 20), P(36, 12, 20), P(36, 0, 20), P(-36, 0, 20)]
    pic.poly(front, BALL_EDGE)
    pic.poly(top, BALL_LIGHT)
    pic.capsule(P(-36, 12, 20), P(36, 12, 20), 2, BALL_EDGE)
    # right leg straight out to the side, toes up
    hip_r, knee_r, ankle_r = P(-12, 24, 0), P(-55, 15, 3), P(-98, 6, 6)
    pic.capsule(hip_r, knee_r, W_THIGH + 1, FAR)
    pic.capsule(knee_r, ankle_r, W_SHIN + 1, FAR)
    pic.capsule(P(-98, 4, 7), P(-100, 21, 5), W_FOOT + 1, FAR)
    # left leg folded back: the shin and foot behind the thigh, the foot beside the hip
    hip_l, knee_l, ankle_l = P(12, 24, 0), P(40, 5, 28), P(34, 4, -15.5)
    pic.capsule(knee_l, ankle_l, W_SHIN + 1, FAR)
    pic.capsule(ankle_l, P(33, 3, -33), W_FOOT + 1, FAR)
    body_front(pic, hip_r, hip_l, P(-28, 78, -2), P(28, 78, -2), P(0, 98, -1))
    pic.capsule(hip_l, knee_l, W_THIGH + 1, NEAR)
    x = P(-64, 0, 0)[0]
    pic.arrow((x, 262), (x - 4, 238), (x, 212), TEAL)
    ds.finish(pic, "Ant pagalvės, nugara tiesi", "hurdler")


ALL = {"S_half_saddle": s_half_saddle, "S_ir_9090": s_ir_9090, "S_hurdler": s_hurdler, "C_1v2": prisoner_jump}

if __name__ == "__main__":
    for name in sys.argv[1:] or list(ALL):
        ALL[name]()
