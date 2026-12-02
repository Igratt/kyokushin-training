"""Core pictures.
- C7 that replaced the carries (no load in the hands): side plank hip lift (public/assets/C_7s.webp).
- bear_plank (2026-12-02): the kata seminar exercise, drawn by tools/add_core.py with the day colour and number.

Usage:  py tools/draw_core.py      (C7 only)
"""
from draw_exercises import ACCENT, Pic, go, side_figure
from draw_variants import along, shift, side_plank, standing_view

ACC = dict(ACCENT, D=(168, 85, 247))


def bear_joints(reach):
    """Bear plank facing left: hands under the shoulders, knees bent under the hips and 2-3 cm off the floor.
    reach: the far (right) arm forward and the near (left) leg back, the opposite arm and leg held together."""
    sh, f_sh, hip = (70, 238), (73, 240), (124, 244)
    j = dict(sh=sh, f_sh=f_sh, hip=hip, head=along(hip, sh, 74),
             n_elbow=(70, 266), n_hand=(70, 293), f_elbow=(75, 267), f_hand=(77, 294),
             n_knee=(122, 289), n_ankle=(165, 282), f_knee=(126, 290), f_ankle=(169, 283))
    j["n_toe"], j["f_toe"] = go(j["n_ankle"], -50, 20), go(j["f_ankle"], -50, 20)
    if reach:
        j["f_elbow"] = go(f_sh, 162, 30)
        j["f_hand"] = go(j["f_elbow"], 162, 27)
        j["n_knee"] = go(hip, 2, 44)
        j["n_ankle"] = go(j["n_knee"], 0, 44)
        j["n_toe"] = go(j["n_ankle"], -84, 20)
    return shift(j, 14)  # centres the widest pose (arm forward, leg back) in the panel


def bear_plank(day, n, name):
    """1 the hold, 2 the opposite arm and leg (the parts in between, one limb at a time, are in the timer)."""
    pic, acc = Pic(), ACC[day]
    for i in range(2):
        pic.panel(i, 262)
        pic.view(300, 262, 1.12)
        j = bear_joints(i == 1)
        side_figure(pic, j)
        if i:
            hand, toe = j["f_hand"], j["n_ankle"]
            pic.arrow((hand[0] + 34, hand[1] - 4), (hand[0] + 18, hand[1] - 16), (hand[0] - 2, hand[1] - 14), acc)
            pic.arrow((toe[0] - 40, toe[1] - 14), (toe[0] - 20, toe[1] - 22), (toe[0] + 2, toe[1] - 16), acc)
        pic.caption("2 · Dešinė ranka + kairė koja" if i else "1 · Keliai 2–3 cm virš žemės")
    pic.badge(n)
    pic.save(name)


def c7s():
    """Side plank hip lift: hips lowered towards the floor, then lifted until the body is straight."""
    pic, acc = Pic(), ACCENT["C"]
    for i in range(2):
        standing_view(pic, i, 1.2)
        j, _ = side_plank(i == 0)
        side_figure(pic, j)
        h = j["hip"]
        if i:
            pic.arrow((h[0] + 16, h[1] + 22), (h[0] + 24, h[1] + 8), (h[0] + 16, h[1] - 8), acc)
        else:
            pic.arrow((h[0] + 16, h[1] - 26), (h[0] + 24, h[1] - 12), (h[0] + 16, h[1] + 2), acc)
        pic.caption("1 · Nuleisk klubus žemyn" if not i else "2 · Kelk aukštai, kūnas tiesus")
    pic.badge(7)
    pic.save("C_7s.webp")


if __name__ == "__main__":
    c7s()
