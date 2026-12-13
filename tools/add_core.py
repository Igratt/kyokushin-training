"""Core work, 2026-12-02. Gratas: the programs lack core exercises, and at a kata seminar a master showed one that was
very hard for him. Bear plank: hands on the floor as for push-ups, knees bent and almost touching the floor. First just
held; then the right arm raised and held, the abs tight all the time and the torso still; the left leg the same; then
the other way round (left arm, right leg); then the opposite arm and leg together, held 3 s, lowered slowly, repeated.
The app's timer runs these parts itself (field segments) and beeps at each new one.

Its variant is a timed dead bug: the same opposite arm and leg with 3 s holds, lying on the back (the picture is the
Ab Wheel variant's, renumbered). Where a program has it on two days, the second day has the pair the other way round,
so the bear plank comes every week although the variants alternate.

  karate-power   A bear | B dead bug (bear as its variant) | C bear   (it had the least core: one exercise a day)
  kyokushin-mix  B bear                                              (A and C have their own core exercises)
  hard-gym       A bear | C dead bug (bear as its variant)
  bodyweight     C dead bug (bear as its variant) | D bear       (2026-12-06, made by make_bodyweight.py)

2026-12-10: the mix is cut first (trim_mix.trim, every day <= 100 min); its core pictures are M_<day><n>[v].webp with
ids M<day><n>, so they never overwrite a mix photo or take an id that the other programs reuse.

Inserted after the strength and speed work, before the endurance finishers. Run after make_bodyweight.py; it runs
add_endurance.py itself, because that one puts the finishers back behind the new exercise and renumbers them.
Idempotent: removes its own exercises and the finishers (by name), then adds them again.

Usage:  py tools/add_core.py
"""
import json
import os

import add_endurance
import trim_mix
from draw_core import bear_plank
from rebadge import rebadge

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PROGRAMS = os.path.join(ROOT, "src", "data", "programs")
ASSETS = os.path.join(ROOT, "public", "assets")
SETS = 3

CROSS = ("Dešinė ranka + kairė koja", "Kairė ranka + dešinė koja")  # each held 15 s, next side at the beep (12-13: at 6 s he felt nothing)

BEAR = dict(
    name="Bear Plank: rankos ir kojos", tag="iš seminaro", reps="2 min 20 s", seconds=140, rest=55, noWeight=True,
    draw=True,
    segments=[("Laikyk: keliai virš žemės", 20), ("Dešinė ranka į priekį", 15), ("Kairė koja atgal", 15),
              ("Kairė ranka į priekį", 15), ("Dešinė koja atgal", 15)] + [(CROSS[i % 2], 15) for i in range(4)],
    description="Pratimas iš kata seminaro. Rankos po pečiais kaip atsispaudimams, keliai sulenkti po klubais ir "
                "pakelti 2–3 cm nuo žemės, nugara tiesi. Visą laiką presas įtemptas ir korpusas nejuda: klubai "
                "nesisuka ir nekyla, net kai pakeli ranką ar koją. Laikmatis pats rodo eigą ir pypteli: 20 s tiesiog "
                "laikai, tada po 15 s dešinė ranka į priekį, kairė koja atgal, kairė ranka, dešinė koja. Paskutinė "
                "dalis – priešinga ranka ir koja kartu, po du kartus kiekvieną pusę: pyptelėjus pakeli ir 15 s laikai, kitas "
                "pyptelėjimas – kita pusė. Kvėpuok ramiai, kvapo nesulaikyk. Jei keliai paliečia žemę, iškart vėl "
                "pakelk ir tęsk.",
    focus="Core: korpusas tvirtas ir nejuda, kai dirba rankos ir kojos, kaip smūgiuojant ir spiriant.")

DEAD_BUG = dict(
    name="Dead Bug (3 s)", tag="ant nugaros", reps="60 s", seconds=60, rest=45, noWeight=True, copy="C_8v.webp",
    segments=[("Laikyk: juosmuo prie grindų", 12)] + [(CROSS[i % 2], 6) for i in range(8)],
    description="Gulėk ant nugaros, rankos ištiestos į lubas, keliai sulenkti 90° virš klubų. Juosmuo visą laiką "
                "prispaustas prie grindų. Laikmatis rodo eigą: 12 s laikai pradinę padėtį, tada pyptelėjus lėtai "
                "tiesi priešingą ranką už galvos ir koją į priekį, kad liktų 2–3 cm virš grindų, 3 s laikai ir lėtai "
                "grąžini; kitas pyptelėjimas – kita pusė. Jei juosmuo kyla nuo grindų, koją tiesk aukščiau.",
    focus="Core: juosmuo lieka prispaustas, kai juda priešinga ranka ir koja.")

# program -> (id prefix, picture name, {day: (main, variant)})
PLAN = {
    "karate-power": ("P", "P_{day}{n}{v}.webp", {"A": (BEAR, DEAD_BUG), "B": (DEAD_BUG, BEAR), "C": (BEAR, DEAD_BUG)}),
    "kyokushin-mix": ("M", "M_{day}{n}{v}.webp", {"B": (BEAR, DEAD_BUG)}),
    "hard-gym": ("G", "G_{day}{n}{v}.webp", {"A": (BEAR, DEAD_BUG), "C": (DEAD_BUG, BEAR)}),
    "bodyweight": ("K", "K_{day}{n}{v}.webp", {"C": (DEAD_BUG, BEAR), "D": (BEAR, DEAD_BUG)}),
}


def picture(spec, day, n, image):
    if spec.get("draw"):
        bear_plank(day, n, image)
    else:
        rebadge(os.path.join(ASSETS, spec["copy"]), os.path.join(ASSETS, image), n)


def main():
    drop = {BEAR["name"], DEAD_BUG["name"]} | {pair[0]["name"] for pair in add_endurance.KINDS.values()}
    for prog_id, (prefix, pattern, days) in PLAN.items():
        path = os.path.normpath(os.path.join(PROGRAMS, prog_id + ".json"))
        with open(path, encoding="utf-8") as f:
            prog = json.load(f)
        if prog_id == "kyokushin-mix":
            trim_mix.trim(prog, drop)
        added = []
        for day in prog["days"]:
            exercises = [e for e in day["exercises"] if e["name"] not in drop]
            if day["id"] in days:
                main_spec, var_spec = days[day["id"]]
                n = len(exercises) + 1
                ex_id = f"{prefix}{day['id']}{n}"
                image, image_v = (pattern.format(day=day["id"], n=n, v=v) for v in ("", "v"))
                picture(main_spec, day["id"], n, image)
                picture(var_spec, day["id"], n, image_v)
                ex = add_endurance.build(main_spec, ex_id, SETS, image)
                ex.pop("tag", None)  # a tag names a variant only
                ex["variants"] = [add_endurance.build(var_spec, ex_id + "v", SETS, image_v)]
                exercises.append(ex)
                added.append(f"{ex_id} {main_spec['name']}")
            day["exercises"] = exercises
        with open(path, "w", encoding="utf-8") as f:
            json.dump(prog, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("core", prog_id, "|", "; ".join(added))
    add_endurance.main()  # the finishers back at the end, numbered after the new exercise, and every limit checked


if __name__ == "__main__":
    main()
