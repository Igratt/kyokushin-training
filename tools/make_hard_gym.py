"""Writes src/data/programs/hard-gym.json: the gym-only program for a break from karate.

4 days, upper / lower twice a week: heavy main lifts (4–6), accessories (8–15), one explosive exercise per day
to keep the speed, the whole-body warm-up before every workout (tools/add_hips.py) and the user's weaker side first
on one-sided exercises (legs: left, chest and back: right, arms: left).

Exercises taken over from the Kyokushin program keep their descriptions and pictures. A picture whose corner
number differs from the new position is copied with the right number (tools/rebadge.py) as G_<day><n>[v].webp.
New pictures come from tools/draw_gym.py.

2026-12-10 cut, every day <= 100 min with the warm-up and stretching (tools/day_time.py; his rule 1 h 40 - 1 h 45):
A without the dumbbell press and row (pressing and pulling again), lateral raise, curl and hanging leg raise; B without
the Bulgarian split squat (the squat again) and calf raise; C without the landmine press (pressing again), rear delt
fly, triceps pushdown and plank (a 2nd core); D without the walking lunges, Cossack squat, single-leg RDL (the hinge
again) and Pallof press (a 2nd core). The finishers: add_endurance.PLAN. Some of the mix exercises reused here are cut
from the mix itself, so by_id comes from tools/trim_mix.py (with their original pictures).

Usage:  py tools/make_hard_gym.py
"""
import copy
import json
import os
import re

import trim_mix
from add_hips import warmup_for
from rebadge import rebadge

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "public", "assets")
MIX = os.path.join(ROOT, "src", "data", "programs", "kyokushin-mix.json")
OUT = os.path.join(ROOT, "src", "data", "programs", "hard-gym.json")

with open(MIX, encoding="utf-8") as f:
    mix = json.load(f)

by_id = trim_mix.by_id()
stretches_of = {d["id"]: d.get("stretches", []) for d in mix["days"]}

KEEP = ("name", "tag", "image", "description", "focus", "seconds", "sides", "startSide")
BONUS_SETS = 1  # extra set for the weaker side on every one-sided exercise
copies = []


def suffix(variant):
    """'' for the exercise, 'v' for its variant; a string is used as is ('v2': a slot's second variant)."""
    return variant if isinstance(variant, str) else "v" if variant else ""


def picture(src_id, day, n, variant):
    """Image path for the exercise at position n: the original if its number matches, else a renumbered copy."""
    src = by_id[src_id]["image"].replace(".png", ".webp")
    old_n = int(re.match(r"[A-Z](\d+)", src_id).group(1))
    if old_n == n:
        return src
    dst = f"assets/G_{day}{n}{suffix(variant)}.webp"
    copies.append((src, dst, n))
    return dst


def reuse(src_id, day, n, sets, reps, rest, variant=False, **extra):
    e = {k: copy.deepcopy(v) for k, v in by_id[src_id].items() if k in KEEP}
    e["image"] = picture(src_id, day, n, variant)
    e.update(sets=sets, reps=reps, restSeconds=rest, **extra)
    e = {"id": f"G{day}{n}{suffix(variant)}", **e}
    return e


def new(day, n, name, sets, reps, rest, description, focus, **extra):
    return {"id": f"G{day}{n}", "name": name, "sets": sets, "reps": reps, "restSeconds": rest,
            "image": f"assets/G_{day}{n}.webp", "description": description, "focus": focus, **extra}


def newv(day, n, name, tag, sets, reps, rest, description, focus, image=None, **extra):
    return {"id": f"G{day}{n}v", "name": name, "tag": tag, "sets": sets, "reps": reps,
            "restSeconds": rest, "image": image or f"assets/G_{day}{n}v.webp", "description": description, "focus": focus, **extra}


def with_variants(e, *variants):
    e["variants"] = list(variants)
    return e


A = [
    with_variants(reuse("B6", "A", 1, 3, "5", 75), reuse("B6v", "A", 1, 3, "5", 75, True)),
    reuse("B2", "A", 2, 4, "4–6", 150),
    with_variants(reuse("B3", "A", 3, 4, "5–8", 120), reuse("B3v", "A", 3, 4, "8–10", 120, True)),
]

B = [
    with_variants(reuse("A1", "B", 1, 3, "3", 75), reuse("A1v", "B", 1, 3, "3", 75, True)),
    reuse("A2", "B", 2, 4, "4–6", 180),
    with_variants(reuse("A3", "B", 3, 3, "6–8", 120), reuse("A3v", "B", 3, 3, "8 / koja", 90, True)),
    with_variants(reuse("A10", "B", 4, 3, "20 s / pusė", 45), reuse("A10v", "B", 4, 3, "6 / pusė", 45, True)),
    with_variants(reuse("C8", "B", 5, 3, "8–12", 60), reuse("C8v", "B", 5, 3, "8 / pusė", 60, True)),
]

C = [
    with_variants(reuse("B1", "C", 1, 3, "4 / pusė", 60), reuse("B1v", "C", 1, 3, "6 / pusė", 60, True)),
    with_variants(new("C", 2, "Incline Dumbbell Press", 4, "8–10", 120,
        "Suolas pakeltas 30–45°. Hanteliai prie krūtinės viršaus, alkūnės apie 45° nuo kūno. Spausk aukštyn, kol rankos tiesios, ir lėtai nuleisk.",
        "Viršutinė krūtinė ir pečiai."),
                  newv("C", 2, "Weighted Push-Ups", "su svoriu", 4, "8–12", 90,
                       "Atsispaudimai su svorio disku ant viršutinės nugaros (uždėk pats ar padeda partneris). Kūnas tiesus, leiskis, kol krūtinė beveik liečia grindis, ir stumk aukštyn. Per sunku: be disko.",
                       "Krūtinė, pečiai ir tricepsas, pečių sąnariams patogiau nei štanga.")),
    with_variants(reuse("B3v", "C", 3, 4, "8–12", 90), reuse("C5v", "C", 3, 4, "6–10", 90, True)),
    with_variants(reuse("B5", "C", 4, 3, "10–12", 90), reuse("B5v", "C", 4, 3, "10–12", 90, True)),
]

D = [
    with_variants(reuse("C1", "D", 1, 3, "3", 75),
                  reuse("C1v2", "D", 1, 3, "5", 75, "v2", noWeight=True),  # 2026-12-10: prisoner jump squat first
                  reuse("C1v", "D", 1, 3, "3", 75, True)),
    reuse("C2", "D", 2, 4, "5", 150),
    with_variants(new("D", 3, "Single-Leg Glute Bridge", 4, "10–12 / koja", 60,
        "Gulėk ant nugaros, vienos kojos pėda ant grindų arti sėdmenų, kita koja ištiesta. Remdamasis kulnu kelk klubus, kol kūnas tiesus nuo pečių iki kelio, viršuje 1–2 s suspausk sėdmenį ir lėtai nuleisk. Per lengva: hantelis ant klubo arba 3 s pauzė viršuje.",
        "Sėdmenys ir klubo tiesimas spyriams, kiekviena koja atskirai.", startSide="left", bonusSets=1),
                  newv("D", 3, "Kettlebell Swing", "gira", 4, "10–12", 75,
                       "Gira tarp kojų, nugara tiesi, klubai atgal. Sprogstamai stumk klubus pirmyn, gira kyla iki krūtinės aukščio iš klubų jėgos, ne rankomis. Viršuje įtempk sėdmenis ir pilvą.",
                       "Sėdmenys ir klubų tiesimas be suolo ir štangos.", image="assets/P_C3.webp")),
    with_variants(reuse("C7", "D", 4, 3, "10–12 / pusė", 60), reuse("C7v", "D", 4, 3, "10 / pusė", 60, True)),
    # 2026-11-24, his ask: knee holds in the mawashi geri and uchi positions. The left leg is weaker, so it goes
    # first and gets the extra set; the timer parts tell him when to change position.
    with_variants(new("D", 5, "Mawashi + Uchi Knee Hold", 3, "20 + 20 s / koja", 45,
        "Stovėk ant vienos kojos, rankos gynyboje. 20 s laikyk kelią iškeltą į šoną klubo aukštyje ir pasuktą kaip "
        "mawashi geri, blauzda lygiagreti grindims. Tada 20 s – kelias priekyje, patrauktas skersai kūno (uchi). "
        "Kelias kuo aukščiau, liemuo tiesus. Per sunku – lengvai prisilaikyk sienos.",
        "Aukštesni spyriai: klubo jėga spyrio pozicijose. Kairė silpnesnė, todėl pirma ir gauna papildomą setą.",
        seconds=40, sides=2, startSide="left", bonusSets=1, noWeight=True,
        segments=[dict(label="Mawashi geri pozicija", seconds=20), dict(label="Uchi pozicija", seconds=20)]),
                  newv("D", 5, "Mawashi + Uchi Knee Raises", "dinamiškai", 3, "5 + 5 / koja", 45,
                       "Stovėk ant vienos kojos, rankos gynyboje. 5 kartus kelk kelią į šoną ir pasuk kaip mawashi "
                       "geri, viršuje 2 s sulaikyk ir lėtai nuleisk. Tada 5 kartus kelk kelią priekyje skersai kūno "
                       "(uchi), viršuje irgi 2 s.",
                       "Klubo jėga ir valdymas spyrio pozicijose, kairė koja pirma.", startSide="left", bonusSets=1,
                       noWeight=True)),
]

UPPER, LOWER = stretches_of["B"], stretches_of["A"]
program = {
    "id": "hard-gym",
    "programName": "Hard Gym 4x",
    "focus": "Karatė pertraukai, 4 d./sav.",
    "goal": "Karatė pertraukai: 4 dienos, viršus ir apačia po du kartus. Sunkūs pagrindiniai kėlimai po 4–6 kartus, "
            "pagalbiniai po 8–15 ir po vieną sprogstamą pratimą, kad neprarastum greičio. Prieš kiekvieną treniruotę "
            "viso kūno apšilimas, vienpusiai pratimai pradedami silpnesne puse ir gauna papildomą setą tik jai.",
    "days": [
        {"id": "A", "name": "A DIENA", "subtitle": "Viršus · jėga", "warmup": warmup_for("upper"), "exercises": A, "stretches": UPPER},
        {"id": "B", "name": "B DIENA", "subtitle": "Apačia · jėga", "warmup": warmup_for("lower"), "exercises": B, "stretches": LOWER},
        {"id": "C", "name": "C DIENA", "subtitle": "Viršus · masė", "warmup": warmup_for("upper"), "exercises": C, "stretches": UPPER},
        {"id": "D", "name": "D DIENA", "subtitle": "Apačia · masė + dubuo", "warmup": warmup_for("lower"), "exercises": D, "stretches": LOWER},
    ],
}


def main():
    for day in program["days"]:
        for e in day["exercises"]:
            for v in [e] + e.get("variants", []):
                if v.get("startSide") and not v.get("bonusSets"):
                    v["sets"] = v["sets"] + BONUS_SETS
                    v["bonusSets"] = BONUS_SETS
    for src, dst, n in copies:
        rebadge(os.path.join(ROOT, "public", src), os.path.join(ROOT, "public", dst), n)
        print("copied", src, "->", dst, "#", n)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(program, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("wrote", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
