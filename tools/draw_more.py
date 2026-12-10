"""Pictures of the variants added 2026-11-10 so that every exercise except the base lifts alternates:
Hard Gym G_<day><n>v.webp and karate power P_<day><n>v.webp. Two panels each, same mannequin style.

Usage:  py tools/draw_more.py [name ...]     (no names = all)

2026-12-10: the variants of the exercises cut from Hard Gym A and C and from karate power B and C are gone
(make_hard_gym.py, make_karate_power.py); the banded front kick moved up to A4.
"""
import math
import sys

import draw_stretches as ds
from draw_exercises import ACCENT, W, Pic, centered, go, side_figure
from draw_variants import (CX, EQUIP_HI, GREY, along, band, cable, front, post, pulley, pushup, rect, shadow, side,
                           standing_view)

ACC = dict(ACCENT, D=(168, 85, 247))


def db_line(pic, hand, ang, col):
    """Dumbbell seen along its length: handle at `ang` (degrees), plates at both ends."""
    a, b = go(hand, ang, 13), go(hand, ang + 180, 13)
    pic.capsule(a, b, 3, GREY)
    for p in (a, b):
        pic.capsule(go(p, ang + 90, 7), go(p, ang - 90, 7), 5, col)


# ------------------------------------------------------------------ Hard Gym
def gc2v():
    """Weighted push-up: a plate on the upper back, chest to the floor."""
    pic, acc = Pic(), ACC["C"]
    for i in range(2):
        standing_view(pic, i, 1.2)
        j = pushup((78, 236), 292) if i == 0 else pushup((84, 266), 292)
        side_figure(pic, j)
        sh, hip = j["sh"], j["hip"]
        a, b = along(sh, hip, 6), along(sh, hip, 34)
        ang = math.degrees(math.atan2(-(hip[1] - sh[1]), hip[0] - sh[0]))
        up = (math.cos(math.radians(ang + 90)) * 11, -math.sin(math.radians(ang + 90)) * 11)
        pic.capsule((a[0] + up[0], a[1] + up[1]), (b[0] + up[0], b[1] + up[1]), 5, acc)
        if i:
            pic.arrow((sh[0] - 14, sh[1] - 44), (sh[0] - 20, sh[1] - 24), (sh[0] - 12, sh[1] - 8), acc)
        pic.caption("1 · Svoris ant nugaros" if not i else "2 · Krūtinė prie grindų")
    pic.badge(2)
    pic.save("G_C2v.webp")


# ------------------------------------------------------------------ karate power
def pa1v():
    """Lateral pogo hops, front view: quick small hops side to side on the balls of the feet."""
    pic, acc = Pic(), ACC["A"]
    for i in range(2):
        standing_view(pic, i)
        cx, up = (CX - 24, 0) if i == 0 else (CX + 24, 16)
        front(pic, (cx - 11, 206 - up), (cx + 11, 206 - up), (cx - 28, 152 - up), (cx + 28, 152 - up), (cx, 132 - up),
              (cx - 9, 290 - up), (cx + 9, 290 - up), (cx - 34, 204 - up), (cx + 34, 204 - up),
              l_knee=(-3, 0), r_knee=(3, 0), l_elbow=(-8, 4), r_elbow=(8, 4))
        if i == 0:
            pic.arrow((cx + 18, 284), (cx + 38, 262), (cx + 58, 284), acc)
            pic.caption("1 · Ant pirštų, kojos kartu")
        else:
            shadow(pic, cx)
            pic.arrow((cx - 18, 268), (cx - 38, 246), (cx - 58, 268), acc)
            pic.caption("2 · Greiti šuoliukai į šonus")
    pic.badge(1)
    pic.save("P_A1v.webp")


def pa3v():
    """Lateral hurdle hops, front view: two-foot jumps sideways over a low hurdle and back."""
    pic, acc = Pic(), ACC["A"]
    for i in range(2):
        standing_view(pic, i)
        rect(pic, CX - 4, 256, CX + 4, 292, EQUIP_HI)
        if i == 0:
            cx = CX - 50
            front(pic, (cx - 13, 226), (cx + 13, 226), (cx - 28, 176), (cx + 28, 176), (cx, 156), (cx - 18, 292),
                  (cx + 18, 292), (cx - 36, 234), (cx + 36, 234), l_knee=(-16, 0), r_knee=(16, 0), l_elbow=(-4, 0),
                  r_elbow=(4, 0))
            pic.arrow((cx + 26, 240), (CX, 196), (CX + 44, 240), acc)
            pic.caption("1 · Pusiau pritūpk šalia kliūties")
        else:
            up = 26
            front(pic, (CX - 12, 206 - up), (CX + 12, 206 - up), (CX - 28, 152 - up), (CX + 28, 152 - up),
                  (CX, 132 - up), (CX - 14, 270 - up), (CX + 14, 270 - up), (CX - 36, 196 - up), (CX + 36, 196 - up),
                  l_knee=(-14, 0), r_knee=(14, 0), l_elbow=(-6, 4), r_elbow=(6, 4))
            shadow(pic, CX)
            pic.caption("2 · Peršok į šoną ir atgal")
    pic.badge(3)
    pic.save("P_A3v.webp")


def pa4v():
    """Banded front kick (mae geri): band from a low post behind to the kicking ankle."""
    pic, acc = Pic(), ACC["A"]
    for i in range(2):
        standing_view(pic, i)
        post(pic, 14, 220)
        anchor = (14, 262)
        pulley(pic, anchor)
        if i == 0:
            j = side((128, 206), (156, 290), (98, 290), (148, 150), (136, 156), torso_ang=86, head_ang=84,
                     knee=(18, 0), elbow=(4, 18), f_elbow=(4, 18))
            band(pic, [anchor, (60, 276), j["f_ankle"]])
            side_figure(pic, j)
            pic.caption("1 · Guma ant kulkšnies")
        else:
            hip = (120, 208)
            j = side(hip, (118, 290), go(hip, 14, 86), (142, 148), (130, 156), torso_ang=100, head_ang=94,
                     knee=(6, 0), f_knee=(0, -16), f_toe=70, elbow=(4, 18), f_elbow=(4, 18))
            band(pic, [anchor, (100, 250), j["f_ankle"]])
            side_figure(pic, j)
            pic.arrow((156, 236), (194, 226), (230, 214), acc)
            pic.caption("2 · Greitas mae geri ir atgal")
    pic.badge(4)
    pic.save("P_A4v.webp")


def pb1v():
    """Speed punches with light dumbbells (2026-11-24; the band version rubbed his thumb and shoulders)."""
    import draw_endurance as de  # it imports this module, so only here
    pic, acc = Pic(), ACC["B"]
    for i in range(2):
        standing_view(pic, i)
        if i == 0:
            de.with_dumbbells(pic, de.stance(), acc)
            pic.caption("1 · Gynyba, lengvi hanteliai")
        else:
            de.with_dumbbells(pic, de.stance(((178, 146), de.GUARD[1]), elbow=(0, 6)), acc)
            pic.arrow((168, 120), (196, 114), (222, 126), acc)
            pic.caption("2 · 10 s greitų tiesių smūgių")
    pic.badge(1)
    pic.save("P_B1v.webp")


def pc1v():
    """Falling start: stand tall, lean forward until you fall, then sprint 5 m."""
    pic, acc = Pic(), ACC["C"]
    for i in range(2):
        standing_view(pic, i)
        if i == 0:
            j = side((132, 208), (118, 290), (112, 290), (138, 254), (132, 256), torso_ang=74, head_ang=72,
                     knee=(4, 0), elbow=(-4, 0), f_elbow=(-4, 0))
            side_figure(pic, j)
            pic.arrow((176, 132), (200, 150), (210, 182), acc)
            pic.caption("1 · Tiesiai, krisk į priekį")
        else:
            hip = (124, 214)
            j = side(hip, (90, 288), (172, 246), (92, 196), (168, 156), torso_ang=58, head_ang=52, knee=(-8, 10),
                     f_knee=(24, -14), n_toe=-20, f_toe=0, elbow=(-16, 4), f_elbow=(10, 16))
            side_figure(pic, j)
            pic.arrow((150, 296), (196, 284), (234, 290), acc)
            pic.caption("2 · Pagauk kritimą sprintu 5 m")
    pic.badge(1)
    pic.save("P_C1v.webp")



def hip_release():
    """Left hip (psoas) release: lying face down, a soft block under the left hip bone and the lower belly.
    One pose, no number badge: the app adds it as the last exercise of every day (R_hip_release.webp)."""
    pic = Pic()
    ds.low(pic, 1.75)
    j = dict(hip=(140, 268), sh=(78, 280), head=(56, 272), n_knee=(186, 284), n_ankle=(230, 289),
             n_toe=go((230, 289), -20, 14), f_knee=(184, 286), f_ankle=(228, 290), f_toe=go((228, 290), -20, 14),
             f_sh=(80, 282), n_elbow=(86, 290), n_hand=(58, 286), f_elbow=(84, 291), f_hand=(60, 287))
    j = centered(j, W / 2)
    hip = j["hip"]
    rect(pic, hip[0] - 18, 276, hip[0] + 14, 292, (125, 211, 252))
    side_figure(pic, j)
    pic.arrow((hip[0] + 34, hip[1] - 54), (hip[0] + 30, hip[1] - 32), (hip[0] + 8, hip[1] - 14), ACC["A"])
    pic.caption("Blokelis po kairiu klubo kaulu · atsipalaiduok 1:30")
    pic.save("R_hip_release.webp")


ALL = dict(gc2v=gc2v, pa1v=pa1v, pa3v=pa3v, pa4v=pa4v, pb1v=pb1v, pc1v=pc1v, hip_release=hip_release)

if __name__ == "__main__":
    for name in (sys.argv[1:] or ALL):
        ALL[name]()
