"""The 2026-12-10 cut of kyokushin-mix ("Karate + Gym Jėgai"): every day at most 100 min by tools/day_time.py.

He trained this program on 2026-12-10: the exercises alone took 2 h 10 min, with the warm-up and the stretching almost
3 hours. His rule: a whole day (warm-up, exercises, core, finishers, stretching) lasts at most 1 h 40 - 1 h 45. Cut
first: isolation and accessory exercises, a repeated movement pattern, a second or third core exercise and a second
finisher (add_endurance.PLAN); then fewer sets. The main lifts, one explosive primer, one karate exercise, the seminar
core, the warm-up and the stretching stay. hard-gym, karate-power and bodyweight are cut in their own scripts.

The mix keeps its base exercises in its own JSON (no script writes them) and the other programs reuse them by id, so a
cut exercise is not deleted: trim() moves it with its variants to tools/mix_spare.json, where by_id() still finds it.
Take an id out of CUT and the next run puts the exercise back in its place (a day is in id order); its picture, if no
program used it any more, comes back from git (commit 732d727).

A kept exercise that moves up gets a renumbered picture M_<day><n>[v].webp (rebadge.py); by_id() hands the other
programs its original picture <day>_<n>[v].webp, so their copies stay the same. The mix's core and finishers are
M_<day><n>[v].webp too, with ids M<day><n> (add_core.py, add_endurance.py): <day>_<n>.webp are the photos the other
programs copy and <day><n> the ids they reuse.

trim() runs in add_core.py, after make_hard_gym / make_karate_power / make_bodyweight have read the mix.
"""
import json
import os
import re

from rebadge import rebadge

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MIX = os.path.join(ROOT, "src", "data", "programs", "kyokushin-mix.json")
SPARE = os.path.join(ROOT, "tools", "mix_spare.json")

CUT = {
    # Bulgarian split squat and explosive step-up (the squat pattern again), calf raise, Pallof press and crunch (a 2nd
    # and 3rd core exercise: the hanging leg raise stays). The jump-squat intervals: add_endurance.PLAN.
    "A": ("A4", "A5", "A6", "A8", "A9"),
    # Landmine press and explosive push-ups (pressing again after the bench), chest-supported row (a 2nd pull), rear
    # delt fly and woodchopper (accessories), plank (a 2nd core: the bear plank stays). The punch-outs: PLAN.
    "B": ("B4", "B5", "B6", "B7", "B8", "B9"),
    # Walking lunges, medicine ball slam (a 2nd explosive exercise), side plank hip lift and bicycle crunch (a 2nd and
    # 3rd core: the ab wheel stays), Cossack squat (the hip slot of add_hips.py).
    "C": ("C4", "C6", "C7", "C9", "C10"),
}
# The exercise and its variants. Were 4: the explosive primers, and the kick hold (2 sets + 1 for the weaker side).
SETS = {"B1": 3, "B10": 3, "C1": 3}

MIX_ID = re.compile(r"([A-Z])(\d+)(v\d*)?")


def original(ex_id):
    """The picture a mix exercise has at its own place: A7 -> assets/A_7.webp, C1v2 -> assets/C_1v2.webp."""
    day, n, v = MIX_ID.fullmatch(ex_id).groups()
    return f"assets/{day}_{n}{v or ''}.webp"


def source(x):
    """The original picture of a mix exercise or variant x (an M_ copy is made from it)."""
    return original(x["id"]) if x["image"].startswith("assets/M_") and MIX_ID.fullmatch(x["id"]) else x["image"]


def load_spare():
    if not os.path.exists(SPARE):
        return {}
    with open(SPARE, encoding="utf-8") as f:
        return json.load(f)


def by_id():
    """Every mix exercise and variant by id, the cut ones too, each with its original picture."""
    with open(MIX, encoding="utf-8") as f:
        mix = json.load(f)
    out = {}
    for e in [e for d in mix["days"] for e in d["exercises"]] + list(load_spare().values()):
        for x in [e] + e.get("variants", []):
            out[x["id"]] = dict(x, image=source(x))
    return out


def picture(x, day, n):
    """The picture with corner number n: the original if that is its number, else a renumbered copy."""
    _, num, v = MIX_ID.fullmatch(x["id"]).groups()
    if int(num) == n:
        return source(x)
    dst = f"assets/M_{day}{n}{v or ''}.webp"
    rebadge(os.path.join(ROOT, "public", source(x).replace(".png", ".webp")), os.path.join(ROOT, "public", dst), n)
    return dst


def number(ex_id):
    return int(MIX_ID.fullmatch(ex_id).group(2))


def trim(prog, drop):
    """Cuts the mix (prog, as loaded): the CUT exercises to the spare file, SETS, the pictures renumbered.
    drop: the names of the core and finisher exercises, which add_core / add_endurance append again."""
    spare = load_spare()
    cut = {i for ids in CUT.values() for i in ids}
    for day in prog["days"]:
        mine = {e["id"]: e for e in day["exercises"] if e["name"] not in drop}
        for k in [k for k in spare if k not in cut and k[0] == day["id"]]:  # taken out of CUT: back into the day
            mine.setdefault(k, spare.pop(k))
        for k in CUT.get(day["id"], ()):
            if k in mine:
                spare[k] = mine.pop(k)
        kept = sorted(mine.values(), key=lambda e: number(e["id"]))
        for n, e in enumerate(kept, 1):
            for x in [e] + e.get("variants", []):
                if e["id"] in SETS:
                    x["sets"] = SETS[e["id"]]
                x["image"] = picture(x, day["id"], n)
        day["exercises"] = kept
    spare = {k: spare[k] for k in sorted(spare, key=lambda k: (k[0], number(k)))}
    with open(SPARE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(spare, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("mix cut, in", os.path.relpath(SPARE, ROOT), "|", " ".join(spare))
