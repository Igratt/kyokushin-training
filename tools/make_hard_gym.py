"""Writes src/data/programs/hard-gym.json: the gym-only program for a break from karate.

4 days, upper / lower twice a week: heavy main lifts (4–6), accessories (8–15), one explosive exercise per day
to keep the speed, the whole-body warm-up before every workout (tools/add_hips.py) and the user's weaker side first
on one-sided exercises (legs: left, chest and back: right, arms: left).

Exercises taken over from the Kyokushin program keep their descriptions and pictures. A picture whose corner
number differs from the new position is copied with the right number (tools/rebadge.py) as G_<day><n>[v].webp.
New pictures come from tools/draw_gym.py.

Usage:  py tools/make_hard_gym.py
"""
import copy
import json
import os
import re

from add_hips import warmup_for
from rebadge import rebadge

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "public", "assets")
MIX = os.path.join(ROOT, "src", "data", "programs", "kyokushin-mix.json")
OUT = os.path.join(ROOT, "src", "data", "programs", "hard-gym.json")

with open(MIX, encoding="utf-8") as f:
    mix = json.load(f)

by_id = {}
for d in mix["days"]:
    for e in d["exercises"]:
        by_id[e["id"]] = e
        for v in e.get("variants", []):
            by_id[v["id"]] = v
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
    with_variants(new("A", 4, "Single-Arm Dumbbell Bench Press", 3, "8–10 / ranka", 90,
        "Gulk ant suolo, hantelis vienoje rankoje prie krūtinės, kita ranka ant klubo. Spausk tiesiai aukštyn ir lėtai nuleisk. Neleisk kūnui suktis į šoną.",
        "Krūtinė po vieną pusę: silpnesnė dešinė pasiveja kairę.", startSide="right"),
                  newv("A", 4, "Dumbbell Floor Press", "ant grindų", 3, "8–10", 90,
                       "Gulėk ant grindų, keliai sulenkti, hanteliai virš krūtinės. Leisk, kol alkūnės (apie 45° nuo kūno) paliečia grindis, trumpai sustok ir spausk abu aukštyn.",
                       "Krūtinė ir tricepsas, saugu pečiams: alkūnės nenusileidžia per žemai.")),
    with_variants(new("A", 5, "Single-Arm Dumbbell Row", 3, "8–10 / ranka", 90,
        "Kelis ir ranka ant suolo, nugara tiesi ir lygiagreti grindims. Trauk hantelį alkūne aukštyn link klubo, viršuje suspausk mentę, lėtai nuleisk.",
        "Nugaros pusės po vieną: dešinė silpnesnė, todėl pirma.", startSide="right"),
                  newv("A", 5, "Inverted Row", "po skersiniu", 3, "8–12", 90,
                       "Skersinis (Smith ar rėmo) maždaug klubų aukštyje. Kabėk po juo tiesiomis rankomis, kulnai ant grindų, kūnas tiesus. Trauk krūtinę prie skersinio, suspausk mentes ir lėtai nusileisk. Per lengva: kojas ant suolo.",
                       "Visa nugara savo svoriu, kaip darei vietoj lyno traukos.")),
    with_variants(new("A", 6, "Lateral Raise", 3, "12–15", 60,
        "Stovėk tiesiai, hanteliai prie šonų, alkūnės šiek tiek sulenktos. Kelk rankas į šonus iki pečių aukščio ir lėtai nuleisk. Nesiūbuok kūnu.",
        "Platesni pečiai ir sveiki pečių sąnariai."),
                  newv("A", 6, "Band Lateral Raise", "guma, viena ranka", 3, "12–15 / ranka", 60,
                       "Užlipk ant gumos galo priešinga koja, kitą galą laikyk ranka prie kito klubo, kad guma eitų įstrižai per kūną. Kelk ranką į šoną iki peties aukščio, alkūnė šiek tiek sulenkta, ir lėtai nuleisk. Pečius laikyk žemai, nekelk jų prie ausų. Per lengva – suimk gumą trumpiau.",
                       "Pečių vidurinė dalis, krūvis didžiausias viršuje, be trapecijų.", startSide="left")),
    with_variants(new("A", 7, "Dumbbell Curl", 3, "10–12 / ranka", 60,
        "Stovėk tiesiai, alkūnės prie šonų. Lenk ranką iki peties, viršuje suspausk ir lėtai nuleisk. Po vieną ranką.",
        "Bicepsas: silpnesnė kairė ranka pasiveja dešinę.", startSide="left"),
                  newv("A", 7, "Hammer Curl", "neutralus suėmimas", 3, "10–12 / ranka", 60,
                       "Stovėk tiesiai, hanteliai prie šonų, delnai atsukti į kūną. Lenk ranką iki peties nekeisdamas suėmimo (nykštys į viršų) ir lėtai nuleisk. Po vieną ranką.",
                       "Bicepsas ir dilbis: stipresnis suėmimas.", startSide="left")),
    with_variants(reuse("A7", "A", 8, 3, "10–15", 60), reuse("A7v", "A", 8, 3, "12–15", 60, True)),
]

B = [
    with_variants(reuse("A1", "B", 1, 3, "3", 75), reuse("A1v", "B", 1, 3, "3", 75, True)),
    reuse("A2", "B", 2, 4, "4–6", 180),
    with_variants(reuse("A3", "B", 3, 3, "6–8", 120), reuse("A3v", "B", 3, 3, "8 / koja", 90, True)),
    with_variants(reuse("A4", "B", 4, 3, "8 / koja", 90), reuse("A4v", "B", 4, 3, "8 / koja", 90, True)),
    with_variants(reuse("A10", "B", 5, 3, "20 s / pusė", 45), reuse("A10v", "B", 5, 3, "6 / pusė", 45, True)),
    with_variants(reuse("A6", "B", 6, 4, "10–12", 60), reuse("A6v", "B", 6, 3, "10–12 / koja", 60, True)),
    with_variants(reuse("C8", "B", 7, 3, "8–12", 60), reuse("C8v", "B", 7, 3, "8 / pusė", 60, True)),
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
    with_variants(reuse("B4", "C", 4, 3, "8 / ranka", 90), reuse("B4v", "C", 4, 3, "8 / ranka", 90, True)),
    with_variants(reuse("B5", "C", 5, 3, "10–12", 90), reuse("B5v", "C", 5, 3, "10–12", 90, True)),
    with_variants(reuse("B7", "C", 6, 3, "12–15", 60), reuse("B7v", "C", 6, 3, "15–20", 45, True)),
    with_variants(new("C", 7, "Cable Triceps Pushdown", 3, "10–15", 60,
        "Stovėk prie lyno, alkūnės prispaustos prie šonų. Spausk rankeną žemyn, kol rankos visiškai ištiestos, ir lėtai grąžink iki krūtinės. Alkūnės nejuda.",
        "Tricepsas: stipresnis spaudimas ir smūgio užbaigimas."),
                  newv("C", 7, "Overhead Dumbbell Triceps Extension", "virš galvos", 3, "10–12", 60,
                       "Abiem rankom laikyk vieną hantelį virš galvos. Alkūnės į viršų ir arti galvos: lenk rankas, kol hantelis už galvos, tada tiesk aukštyn. Alkūnės nejuda, pilvas įtemptas.",
                       "Ilgoji tricepso galva: stipresnis smūgio užbaigimas.")),
    with_variants(reuse("B9", "C", 8, 3, "45–60 s", 45), reuse("B9v", "C", 8, 3, "40 s / pusė", 45, True)),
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
    with_variants(reuse("C4", "D", 4, 3, "10 / koja", 90), reuse("C4v", "D", 4, 3, "8 / koja", 90, True)),
    with_variants(reuse("C10", "D", 5, 3, "6 / pusė", 60), reuse("C10v", "D", 5, 3, "45 s", 45, True)),
    with_variants(reuse("A3v", "D", 6, 3, "8 / koja", 75), reuse("B10v", "D", 6, 3, "5 / koja", 45, True)),
    with_variants(reuse("C7", "D", 7, 3, "10–12 / pusė", 60), reuse("C7v", "D", 7, 3, "10 / pusė", 60, True)),
    with_variants(reuse("A8", "D", 8, 3, "10 / pusė", 50), reuse("A8v", "D", 8, 3, "10 / pusė", 50, True)),
    # 2026-11-24, his ask: knee holds in the mawashi geri and uchi positions. The left leg is weaker, so it goes
    # first and gets the extra set; the timer parts tell him when to change position.
    with_variants(new("D", 9, "Mawashi + Uchi Knee Hold", 3, "20 + 20 s / koja", 45,
        "Stovėk ant vienos kojos, rankos gynyboje. 20 s laikyk kelią iškeltą į šoną klubo aukštyje ir pasuktą kaip "
        "mawashi geri, blauzda lygiagreti grindims. Tada 20 s – kelias priekyje, patrauktas skersai kūno (uchi). "
        "Kelias kuo aukščiau, liemuo tiesus. Per sunku – lengvai prisilaikyk sienos.",
        "Aukštesni spyriai: klubo jėga spyrio pozicijose. Kairė silpnesnė, todėl pirma ir gauna papildomą setą.",
        seconds=40, sides=2, startSide="left", bonusSets=1, noWeight=True,
        segments=[dict(label="Mawashi geri pozicija", seconds=20), dict(label="Uchi pozicija", seconds=20)]),
                  newv("D", 9, "Mawashi + Uchi Knee Raises", "dinamiškai", 3, "5 + 5 / koja", 45,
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
