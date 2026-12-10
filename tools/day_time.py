"""How long every program day really takes, in minutes (2026-12-10).

Why: on 2026-12-10 he trained "Karate + Gym Jėgai" and the exercises alone took 2 h 10 min although he skipped one;
with the warm-up and the stretching almost 3 hours. His rule: a whole day (warm-up, exercises, core, finishers,
stretching) lasts at most 1 h 40 - 1 h 45. By this model every day of every program is kept at <= 100 min.

Model, in seconds:
- exercise: every set = work + restSeconds. Work = seconds x sides for a timed exercise (a timer in parts sums to its
  seconds), else ~40 s a set, doubled for per-side work ("/ koja", "/ pusė", "/ ranka" or sides 2); a weak-side-only
  bonus set is one side. Plus 90 s changeover (moving, loading the bar, the weight dialog), plus 4 min of warm-up sets
  before the day's first heavy barbell lift. The app's automatic hip release (programs.ts HIP_RELEASE) counts too.
- finishers (the endurance blocks of tools/add_endurance.py): the same formula.
- warm-up and cool-down: the sum of hold x sides plus 10 s an item.
- K: one factor on everything. Calibrated on the program as he trained it (commit 732d727): the longest
  kyokushin-mix day (B) - its exercise list as the app shows it (exercises + finishers) minus one average exercise -
  comes out at 130 min, his real 2 h 10.

Usage:  py tools/day_time.py                      the table (minutes, K applied)
        py tools/day_time.py --calibrate MIX.json  K from that kyokushin-mix.json
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PROGRAMS = os.path.join(ROOT, "src", "data", "programs")
ORDER = ("kyokushin-mix", "karate-power", "hard-gym", "bodyweight")

K = 1.108  # py tools/day_time.py --calibrate <kyokushin-mix.json of commit 732d727>
REAL_MINUTES = 130  # his exercises on 2026-12-10, one exercise skipped

REP_SET = 40  # seconds a set of reps takes
CHANGEOVER = 90
HEAVY_WARMUP = 240  # warm-up sets before the day's first heavy barbell lift
HEAVY = {"Back Squat", "Bench Press", "Trap-Bar Deadlift", "Push Press", "Romanian Deadlift"}
ITEM = 10  # a warm-up or cool-down item: getting into position
HIP_RELEASE = {"name": "Kairio klubo atpalaidavimas ant blokelio", "sets": 1, "reps": "1 min 30 s",
               "restSeconds": 0, "seconds": 90, "sides": 1}  # src/data/programs.ts, the end of every day
PER_SIDE = re.compile(r"/\s*(koja|pusė|ranka)", re.I)

# The endurance finishers, main and variant names (tools/add_endurance.py KINDS).
FINISHERS = {"Jump Squat Intervals", "Kick Intervals", "Punch-Outs (hanteliai)", "Plate Press-Outs",
             "Guard Hold (sunkus)", "Dumbbell Guard Punches", "Kova: pagrindinis laikas", "Kova su kelių smūgiais",
             "Kova: pratęsimai", "Pratęsimai su kelių smūgiais", "Raundai su maišu", "Šokdynė + šešėlis",
             "Šešėlio serijos"}


def exercise_seconds(e):
    """One exercise, raw seconds, without the barbell warm-up sets."""
    sides = 2 if e.get("sides") == 2 or ("seconds" not in e and PER_SIDE.search(e["reps"])) else 1
    one_side = e["seconds"] if "seconds" in e else REP_SET
    bonus = e.get("bonusSets", 0)
    work = (e["sets"] - bonus) * one_side * sides + bonus * one_side
    return work + e["sets"] * e["restSeconds"] + CHANGEOVER


def guided_seconds(items):
    return sum(i["hold"] * i.get("sides", 1) + ITEM for i in items or [])


def columns(day):
    """Raw seconds of a day: warm-up, exercises (with the hip release), finishers, cool-down."""
    ex = fin = 0
    heavy_done = False
    for e in day["exercises"]:
        s = exercise_seconds(e)
        if e["name"] in HEAVY and not heavy_done:
            s += HEAVY_WARMUP
            heavy_done = True
        if e["name"] in FINISHERS:
            fin += s
        else:
            ex += s
    ex += exercise_seconds(HIP_RELEASE)
    return {"warmup": guided_seconds(day.get("warmup")), "exercises": ex, "finishers": fin,
            "cooldown": guided_seconds(day.get("stretches"))}


def minutes(raw_seconds, k=None):
    return raw_seconds * (K if k is None else k) / 60


def day_minutes(day, k=None):
    c = columns(day)
    return minutes(sum(c.values()), k)


def calibrate(mix):
    """K so that the longest day's exercise list minus one average exercise lasts REAL_MINUTES."""
    best = None
    for day in mix["days"]:
        c = columns(day)
        listed = c["exercises"] + c["finishers"]
        if best is None or listed > best[1]:
            avg = (listed - exercise_seconds(HIP_RELEASE)) / len(day["exercises"])
            best = (day["id"], listed, avg)
    day_id, listed, avg = best
    return REAL_MINUTES * 60 / (listed - avg), day_id, listed / 60, avg / 60


def load(name, folder=PROGRAMS):
    with open(os.path.join(folder, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def table(folder=PROGRAMS):
    print(f"K = {K}   minutes   (warm-up | exercises incl. core + hip release | finishers | cool-down | total)")
    worst = 0
    for name in ORDER:
        prog = load(name, folder)
        print(f"{prog['programName']} ({name})")
        for day in prog["days"]:
            c = {k: minutes(v) for k, v in columns(day).items()}
            total = sum(c.values())
            worst = max(worst, total)
            print(f"  {day['id']} {day.get('subtitle', ''):34.34} {c['warmup']:5.1f} {c['exercises']:6.1f} "
                  f"{c['finishers']:5.1f} {c['cooldown']:5.1f} {total:6.1f}{'  > 100' if total > 100.05 else ''}")
    print(f"longest day: {worst:.1f} min")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--calibrate":
        with open(sys.argv[2], encoding="utf-8") as f:
            k, day_id, listed, avg = calibrate(json.load(f))
        print(f"longest day {day_id}: exercise list {listed:.1f} min raw, average exercise {avg:.1f} min, "
              f"K = {REAL_MINUTES} / ({listed:.1f} - {avg:.1f}) = {k:.3f}")
        return
    table()


if __name__ == "__main__":
    main()
