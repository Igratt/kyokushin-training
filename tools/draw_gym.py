"""Draws the new exercise pictures of the Hard Gym program (public/assets/G_<day><n>.webp): two panels each.

Usage:  py tools/draw_gym.py [name ...]     (no names = all)
Pictures reused from the Kyokushin program are copied with the right number by tools/make_hard_gym.py.

2026-12-10: A4-A7 and C7 were cut (make_hard_gym.py); the knee holds moved up to D5.
"""
import math
import sys

from draw_exercises import FAR, NEAR, W_FOOT, W_SHIN, W_THIGH, Pic, go, side_figure
from draw_variants import CX, EQUIP, EQUIP_HI, arc_pts, db_end, front, limb, rect, standing_view

ACC = {"A": (59, 130, 246), "B": (249, 115, 22), "C": (34, 197, 94), "D": (168, 85, 247)}


def gc2():
    """Incline dumbbell press."""
    pic, acc = Pic(), ACC["C"]
    for i in range(2):
        standing_view(pic, i, 1.1)
        seat = 246
        back0 = (176, seat + 2)
        pic.capsule(back0, go(back0, 145, 116), 11, EQUIP_HI)
        rect(pic, 168, seat, 226, seat + 9, EQUIP_HI)
        rect(pic, 190, seat + 9, 200, 300, EQUIP)
        hip = (180, 236)
        sh = go(hip, 145, 54)
        f_sh = (sh[0] - 3, sh[1] + 2)
        n_knee, n_ankle = limb(hip, (236, 292), 44, 44, (232, 230))
        f_knee, f_ankle = limb(hip, (230, 292), 44, 44, (226, 232))
        if i == 0:
            n_elbow = go(sh, -122, 29)
            n_hand = go(n_elbow, 58, 27)
        else:
            n_elbow = go(sh, 64, 29)
            n_hand = go(n_elbow, 70, 27)
        f_elbow, f_hand = (n_elbow[0] - 3, n_elbow[1] + 2), (n_hand[0] - 3, n_hand[1] + 2)
        j = dict(hip=hip, sh=sh, head=go(sh, 145, 20), n_knee=n_knee, n_ankle=n_ankle, n_toe=go(n_ankle, 0, 18),
                 f_knee=f_knee, f_ankle=f_ankle, f_toe=go(f_ankle, 0, 18), f_sh=f_sh, n_elbow=n_elbow, n_hand=n_hand,
                 f_elbow=f_elbow, f_hand=f_hand)
        side_figure(pic, j)
        db_end(pic, n_hand, acc)
        if i:
            pic.arrow((196, 206), (204, 180), (190, 158), acc)
        pic.caption("1 · Hanteliai prie krūtinės" if not i else "2 · Spausk aukštyn")
    pic.badge(2)
    pic.save("G_C2.webp")


def gd3():
    """Single-leg glute bridge on the floor: one foot flat, the other leg straight, hips lifted."""
    pic, acc = Pic(), ACC["D"]
    for i in range(2):
        standing_view(pic, i, 1.15)
        sh = (62, 284)
        hip = (128, 284) if i == 0 else (134, 250)
        f_knee, f_ankle = limb(hip, (190, 290), 44, 44, (hip[0] + 30, hip[1] - 60))
        d = (f_knee[0] - hip[0], f_knee[1] - hip[1]) if i == 0 else (hip[0] - sh[0], hip[1] - sh[1])
        u = (d[0] / math.hypot(*d), d[1] / math.hypot(*d))
        n_knee = (hip[0] + u[0] * 44, hip[1] + u[1] * 44)
        n_ankle = (hip[0] + u[0] * 88, hip[1] + u[1] * 88)
        ang = math.degrees(math.atan2(-u[1], u[0]))
        j = dict(hip=hip, sh=sh, head=go(sh, 178, 20), n_knee=n_knee, n_ankle=n_ankle, n_toe=go(n_ankle, ang + 90, 14),
                 f_knee=f_knee, f_ankle=f_ankle, f_toe=go(f_ankle, 0, 18), f_sh=(sh[0] + 2, sh[1] + 2),
                 n_elbow=(sh[0] + 28, 290), n_hand=(sh[0] + 54, 291), f_elbow=(sh[0] + 26, 291), f_hand=(sh[0] + 52, 292))
        side_figure(pic, j)
        if i:
            pic.arrow((hip[0] - 6, 290), (hip[0] - 12, 274), (hip[0] - 4, 262), acc)
        pic.caption("1 · Viena koja tiesi, klubai žemai" if not i else "2 · Kelk klubus, spausk sėdmenį")
    pic.badge(3)
    pic.save("G_D3.webp")


def knee_holds(name, caps, arrows):
    """One-leg stance from the front, the weaker left leg working (on the viewer's right). 1: the mawashi geri chamber,
    knee forward and out at hip height, turned over, the shin flat out to the side. 2: the uchi position, knee high in
    front and across the body, the shin hanging. The working leg is drawn again on top: in 2 it is in front of the body."""
    pic, acc = Pic(), ACC["D"]
    for i in range(2):
        standing_view(pic, i)
        if i == 0:   # lean away from the knee, the working hip a little higher
            l_hip, r_hip, l_sh, r_sh, head = (CX - 12, 208), (CX + 12, 202), (CX - 34, 156), (CX + 20, 150), (CX - 10, 132)
            knee, ankle, toe = (CX + 38, 184), (CX + 78, 188), (CX + 89, 190)
        else:
            l_hip, r_hip, l_sh, r_sh, head = (CX - 12, 207), (CX + 12, 204), (CX - 30, 155), (CX + 24, 152), (CX - 4, 132)
            knee, ankle, toe = (CX - 8, 186), (CX - 2, 228), (CX + 1, 239)
        foot = (CX - 16, 292)
        front(pic, l_hip, r_hip, l_sh, r_sh, head, foot, ankle, (head[0] - 12, head[1] + 8), (head[0] + 12, head[1] + 4),
              l_knee=(-4, 0), l_elbow=(-8, 16), r_elbow=(8, 16), r_knee_pt=knee, feet=False)
        pic.capsule((foot[0] + 2, foot[1] + 4), (foot[0] - 11, foot[1] + 4), W_FOOT + 1, FAR)
        pic.capsule(r_hip, knee, W_THIGH + 1, NEAR)
        pic.capsule(knee, ankle, W_SHIN + 1, NEAR)
        pic.capsule(ankle, toe, W_FOOT + 1, NEAR)
        if arrows:
            if i == 0:
                pic.arrow((CX + 40, 262), (CX + 72, 250), (CX + 66, 214), acc)
            else:
                pic.arrow((CX + 34, 262), (CX + 42, 226), (CX + 22, 198), acc)
        pic.caption(caps[i])
    pic.badge(5)
    pic.save(name)


def gd5():
    """Knee holds, 20 s in each position (2026-11-24, his ask)."""
    knee_holds("G_D5.webp", ("1 · Mawashi: kelias į šoną, 20 s", "2 · Uchi: kelias skersai, 20 s"), False)


def gd5v():
    """The same two positions as raises with a 2 s pause at the top."""
    knee_holds("G_D5v.webp", ("1 · Kelk į šoną, 2 s viršuje", "2 · Kelk skersai, 2 s viršuje"), True)


ALL = dict(gc2=gc2, gd3=gd3, gd5=gd5, gd5v=gd5v)

if __name__ == "__main__":
    for key in sys.argv[1:] or list(ALL):
        ALL[key]()
