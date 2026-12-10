"""Writes src/data/programs/bodyweight.json: "Karate Bodyweight 4x", bodyweight karate work + one heavy lift a day.

His ask (2026-12-06): Hard Gym made him bulky, the chest gets in the way when the technique needs the elbows
together, and the arms are stiff. He wants a strong AND flexible body for karate, no dumbbells. His answers: 4 days
a week INSTEAD of the gym, ~55-60 min; he has a pull-up bar, a band, a soft ball or pillow, the floor and a wall;
10+ pull-ups and 40+ push-ups.

Rules: hard bodyweight versions and few reps, every set ends 1-2 reps before failure (strength, not size); more
pulling than pushing; no chest isolation. Every day ends with ~8-9 min of stretching: upper days chest, shoulders and
arms (dead hang, biceps, eagle arms for the elbows), lower days hips and splits. Weaker side first plus one extra set,
like the other programs (legs: left, chest and back: right).

  A upper strength | B lower + kicks | C upper speed (A's pairs the other way round) | D lower power + hips
  Core: add_core.py (C dead bug / bear, D bear / dead bug). Finishers: add_endurance.py (A fight, B shadow, C Tabata).

His ask (2026-12-07): every day starts with one heavy gym lift so he keeps his strength: A Bench Press, B Back Squat,
C Push Press, D Trap-Bar Deadlift, 3 sets of 3-5 with the weight dialog, on top
of everything else: he does NOT want less mass, only no constant pump and no gym-bro look. Every day got ~15 min
longer.

Pictures: new ones from tools/draw_bodyweight.py (KD_*.webp, named after the slot each was drawn for: KD_A1 = Archer
Pull-Ups with corner number 1; S_hang/eagle/biceps/bridge/frog, W_ball_squeeze). Every slot whose number differs gets
a renumbered copy (rebadge.py) K_<day><n>[v].webp, so a source picture is never overwritten. A slot's second
variant has the suffix v2 (K_D2v2.webp, the mix's C_1v2.webp has corner number 1).

His ask (2026-12-10): hips and pelvis are very tight (he could not sit upright in the hurdler straddle), so every
day's stretching ends with add_stretches.PELVIS, and the prisoner jump squat is D slot 2's second variant.
Pipeline: add_stretches -> add_variants -> add_hips -> make_hard_gym -> make_karate_power -> make_bodyweight -> add_core.

Usage:  py tools/make_bodyweight.py
"""
import copy
import json
import os
import re

from add_hips import warmup_for
from add_stretches import PELVIS
from add_stretches import S as STRETCHES
from rebadge import rebadge

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PROGRAMS = os.path.join(ROOT, "src", "data", "programs")
OUT = os.path.join(PROGRAMS, "bodyweight.json")

by_id = {}
for _name in ("kyokushin-mix", "karate-power", "hard-gym"):
    with open(os.path.join(PROGRAMS, _name + ".json"), encoding="utf-8") as f:
        for d in json.load(f)["days"]:
            for e in d["exercises"]:
                for x in [e] + e.get("variants", []):
                    by_id[x["id"]] = x

# Explosive Pull-Ups: karate's texts on the mix photo (rebadge finds no badge on karate's copy P_B7)
EXPLOSIVE_PULL = dict(by_id["PB7"], image=by_id["B3"]["image"])

KEEP = ("name", "tag", "image", "description", "focus", "seconds", "sides", "startSide", "segments")
BONUS_SETS = 1
copies = []
STOP = " Setą baik 1–2 kartojimais prieš nesėkmę: jėga, ne masė."


def number(image):
    """The corner number from the file name: C_1.webp, C_1v.webp and C_1v2.webp (a second variant) are all 1."""
    return int(re.search(r"(\d+)(?:v\d*)?\.(?:webp|png)$", image).group(1))


def suffix(variant):
    """'' for the exercise, 'v' for its variant; a string is used as is ('v2': a slot's second variant)."""
    return variant if isinstance(variant, str) else "v" if variant else ""


def picture(image, day, n, variant):
    """The picture with corner number n: the same file if the number fits, else a renumbered copy."""
    src = image.replace(".png", ".webp")
    if number(src) == n:
        return src
    dst = f"assets/K_{day}{n}{suffix(variant)}.webp"
    copies.append((src, dst, n))
    return dst


def ex_id(day, n, variant):
    return f"K{day}{n}{suffix(variant)}"


def reuse(src, day, n, sets, reps, rest, variant=False, **extra):
    """An exercise of another program (by its id) or of this one (its dict), set up for this slot."""
    base = by_id[src] if isinstance(src, str) else src
    e = {k: copy.deepcopy(v) for k, v in base.items() if k in KEEP}
    if not variant:
        e.pop("tag", None)  # a tag names a variant only
    e["image"] = picture(e["image"], day, n, variant)
    e.update(sets=sets, reps=reps, restSeconds=rest, **extra)
    return {"id": ex_id(day, n, variant), **e}


def new(drawn, day, n, name, sets, reps, rest, description, focus, variant=False, tag=None, **extra):
    """An exercise drawn for this program; its picture is KD_<drawn>.webp."""
    e = {"id": ex_id(day, n, variant), "name": name}
    if tag:
        e["tag"] = tag
    e.update(sets=sets, reps=reps, restSeconds=rest, image=picture(f"assets/KD_{drawn}.webp", day, n, variant),
             description=description, focus=focus, **extra)
    return e


HEAVY = set()  # ids of the gym lifts: they keep the weight dialog
WARM_UP_SETS = " Prieš darbinius setus 2–3 lengvesni įšilimo setai."


def heavy(src, day, rest, focus):
    """One of his gym lifts as the day's first exercise (his ask 2026-12-07): 3 heavy sets, no variant."""
    e = reuse(src, day, 1, 3, "3–5", rest, focus=focus)
    e["description"] += WARM_UP_SETS + STOP
    HEAVY.add(e["id"])
    return e


def with_variants(e, *variants):
    e["variants"] = list(variants)
    return e


# ---- A: upper body, strength --------------------------------------------------------------------------------------
# A1, A2, ... are the slots the pictures were drawn for (KD_A1, ...); the day lists below set the current slots.
A1 = new("A1", "A", 2, "Archer Pull-Ups", 3, "3–5 / pusė", 120,
         "Suimk skersinį labai plačiai, apie dvigubą pečių plotį. Trauk krūtinę prie vienos rankos, kita ranka lieka "
         "beveik tiesi ir slysta skersiniu. Lėtai nusileisk, kitą kartą trauk prie kitos rankos. Pečiai žemyn, kūnas "
         "nesisupa. Pradėk dešine (silpnesnė nugaros pusė). Per sunku – tiesią ranką šiek tiek sulenk." + STOP,
         "Nugaros ir rankų jėga be masės: stiprus traukimas, sveiki pečiai, tiesi laikysena.", startSide="right")
A2 = new("A2", "A", 3, "Pike Push-Ups", 3, "6–10", 90,
         "Kojų pirštai ant kėdės, delnai ant grindų kiek plačiau nei pečiai, klubai aukštai, liemuo beveik statmenas. "
         "Lenk alkūnes atgal, ne į šonus, ir leisk galvą žemyn tarp rankų iki pat grindų, tada stumk aukštyn. "
         "Lengviau – kojos ant grindų." + STOP,
         "Pečių jėga be krūtinės: rankos ir gynyba ilgiau laikosi aukštai, krūtinė neauga.")
A2v = new("A2v", "A", 3, "Wall Handstand Hold", 3, "30 s", 75,
          "Nugara į sieną, delnai ant grindų 15–20 cm nuo jos. Mostu užmesk kojas, kulnai lengvai atremti į sieną. "
          "Rankos tiesios, ausys tarp rankų, pilvas ir sėdmenys įtempti, nugara neišlinkusi. Stumk grindis nuo savęs. "
          "Lipk žemyn ramiai, po vieną koją.",
          "Pečių jėga ir atvėrimas: rankos laisviau kyla virš galvos, tvirtas korpusas.",
          variant=True, tag="prie sienos", seconds=30)
A3 = new("A3", "A", 4, "Archer Push-Ups", 3, "5–8 / pusė", 90,
         "Delnai labai plačiai, pirštai šiek tiek į šonus. Leiskis prie vienos rankos, kita lieka tiesi: krūtinė "
         "nusileidžia prie sulenktos rankos delno, tada stumk aukštyn, kitą kartą į kitą pusę. Kūnas tiesus kaip "
         "lenta. Pradėk dešine (silpnesnė krūtinė)." + STOP,
         "Stūmimo jėga mažai kartojimų: tvirtas smūgis be krūtinės masės.", startSide="right")
A4 = new("A4", "A", 5, "Band Face Pull", 3, "15", 45,
         "Guma pritvirtinta prie skersinio ar durų veido aukštyje. Laikyk galus, žingsnis atgal, rankos tiesios. Trauk "
         "gumą prie veido: alkūnės aukštai ir į šonus, rankos baigia prie ausų, mentės suspaustos. 2 s palaikyk, "
         "lėtai grąžink.",
         "Pečių galas ir mentės: pečiai atgal ir sveiki, krūtinė nebetraukia jų į priekį.")
EXPLOSIVE_PUSH = "Kuo greičiau atsispirk, delnai atsiplėšia nuo žemės. Ne iki nesėkmės: kai greitis krenta, baik."

A = [
    heavy("B2", "A", 150, "Išlaiko stūmimo jėgą: sunku, bet mažai kartojimų – jėga lieka, raumuo neužsipumpuoja."),
    with_variants(A1, reuse(EXPLOSIVE_PULL, "A", 2, 3, "4–6", 120, True)),
    with_variants(A2, A2v),
    with_variants(A3, reuse("B6", "A", 4, 3, "5–6", 90, True, focus=EXPLOSIVE_PUSH)),
    with_variants(A4, reuse("B7v", "A", 5, 3, "20", 45, True)),
]

# ---- B: lower body, strength + kicks ------------------------------------------------------------------------------
B1 = new("B1", "B", 2, "Pistol Squat", 3, "4–6 / koja", 90,
         "Stovėk ant vienos kojos, kitą kelk į priekį, rankos pirmyn. Lėtai leiskis iki galo, kulnas prie žemės, kelis "
         "virš pėdos pirštų, laisva koja tiesi priekyje. Kilk stumdamas per kulną. Per sunku – leiskis ant kėdės "
         "krašto ir atsistok be rankų. Pradėk kaire (silpnesnė)." + STOP,
         "Vienos kojos jėga ir pusiausvyra: tvirta atraminė koja spiriant.", startSide="left")
B1v = new("B1v", "B", 2, "Shrimp Squat", 3, "4–6 / koja", 90,
          "Stovėk ant vienos kojos, kitą sulenk atgal ir ranka laikyk už pėdos, laisva ranka pirmyn. Lėtai leiskis ant "
          "atraminės kojos, kol galinis kelias lengvai paliečia žemę (padėk ką nors minkšto), ir atsistok. Pradėk "
          "kaire." + STOP,
          "Vienos kojos jėga ir šlaunies priekio tempimas vienu metu.",
          variant=True, tag="koja už nugaros", startSide="left")
B2 = new("B2", "B", 3, "Nordic Curl", 3, "4–6", 120,
         "Atsiklaupk ant minkšto, kulnus užkišk po sofa ar lova. Kūnas tiesus nuo kelių iki galvos, sėdmenys įtempti. "
         "Leiskis į priekį lėtai, per 4–5 s, kiek gali nesulenkęs klubų, rankomis sugauk kritimą prie grindų ir "
         "atsistumk atgal. Kas kartą stenkis sustoti vis žemiau.",
         "Šlaunų galas: greitesni ir saugesni spyriai, mažiau patempimų.")

B = [
    heavy("A2", "B", 150, "Išlaiko kojų jėgą: tvirta stovėsena ir galingi spyriai."),
    with_variants(B1, B1v),
    with_variants(B2, reuse("GD3", "B", 3, 3, "10–12 / koja", 60, True)),
    with_variants(reuse("B10v", "B", 4, 3, "5 / koja", 45), reuse("A10v", "B", 4, 3, "6 / pusė", 45, True)),
    with_variants(reuse("B10", "B", 5, 3, "15 s / koja", 45), reuse("PA5", "B", 5, 3, "6 / koja", 60, True)),
]

# ---- C: upper body, speed (A's pairs the other way round) + core --------------------------------------------------
C4 = new("C4", "C", 5, "Hanging L-Sit", 4, "15–20 s", 60,
         "Kabėk ant skersinio, pečiai įtempti, ne prie ausų. Tiesias kojas kelk į priekį iki horizontalės ir laikyk, "
         "kojos kartu, pirštai ištiesti. Per sunku – laikyk sulenktus kelius prie krūtinės.",
         "Presas ir klubų lenkiamieji: aukštesni keliai ir spyriai, tvirtas korpusas smūgiui.", seconds=20)
C4v = new("C4v", "C", 5, "Hollow Body Hold", 4, "30 s", 45,
          "Gulėk ant nugaros, juosmuo prispaustas prie grindų. Pakelk pečius, ištiestas rankas už galvos ir tiesias "
          "kojas 20–30 cm nuo grindų ir laikyk. Juosmuo kyla – kelk kojas aukščiau arba sulenk kelius.",
          "Viso korpuso įtampa kaip per kime: kūnas vienas blokas smūgiuojant ir gaunant smūgius.",
          variant=True, tag="ant grindų", seconds=30)

C = [
    heavy("C3", "C", 120, "Jėga iš kojų per korpusą į rankas virš galvos, kaip smūgyje: stiprūs pečiai."),
    with_variants(reuse(EXPLOSIVE_PULL, "C", 2, 3, "4–6", 120), reuse(A1, "C", 2, 3, "3–5 / pusė", 120, True)),
    with_variants(reuse("B6", "C", 3, 3, "5–6", 90, focus=EXPLOSIVE_PUSH), reuse(A3, "C", 3, 3, "5–8 / pusė", 90, True)),
    with_variants(reuse(A2v, "C", 4, 3, "30 s", 75), reuse(A2, "C", 4, 3, "6–10", 90, True)),
    with_variants(C4, C4v),
]

# ---- D: lower body, power + hips ------------------------------------------------------------------------------------
SQUEEZE = [{"label": "Spausk iš visų jėgų", "seconds": 5}, {"label": "Atleisk", "seconds": 5}] * 6
D2v = new("D2v", "D", 3, "Ball Squeeze", 3, "60 s", 45,
          "Gulėk ant nugaros, keliai sulenkti, pėdos ant grindų, tarp kelių minkštas kamuolys ar sulankstyta pagalvė. "
          "Laikmatis veda: pyptelėjus 5 s spausk keliais iš visų jėgų, kitas pyptelėjimas – 5 s atleisk. Juosmuo prie "
          "grindų, kvapo nesulaikyk.",
          "Kirkšnis ir šlaunų vidus: saugo spiriant, tvirtesnė sanchin ir kiba dachi.",
          variant=True, tag="kamuolys tarp kelių", seconds=60, segments=SQUEEZE)
D3 = new("D3", "D", 4, "Cossack Squat (savo svoriu)", 3, "6 / pusė", 60,
         "Plačiai išsižergk, pėdos šiek tiek į šonus. Lėtai leiskis ant vienos kojos iki galo, kulnas prie žemės, kita "
         "koja tiesi, pirštai į viršų. Krūtinė aukštai, rankos priekyje. Pakilk ir pereik į kitą pusę. Pradėk kaire.",
         "Pritraukiamieji ir klubai: gilesnė stovėsena, lankstesni klubai spyriams.", startSide="left")

D = [
    heavy("C2", "D", 150, "Išlaiko visos nugaros ir kojų jėgą: tvirtas pagrindas kiekvienam judesiui."),
    with_variants(reuse("A5v", "D", 2, 3, "5 / koja", 90), reuse("PA3", "D", 2, 3, "4 / koja", 75, True),
                  reuse("C1v2", "D", 2, 3, "6", 90, "v2")),  # 2026-12-10: prisoner jump squat
    with_variants(reuse("A10", "D", 3, 3, "25 s / pusė", 45, seconds=25, startSide="left"), D2v),
    with_variants(D3, reuse("C10v", "D", 4, 3, "45 s", 45, True)),
    with_variants(reuse("GD9", "D", 5, 3, "20 + 20 s / koja", 45), reuse("GD9v", "D", 5, 3, "5 + 5 / koja", 45, True)),
]

# ---- Stretches: upper days chest, shoulders, arms; lower days hips and splits -------------------------------------
ST = dict(STRETCHES)
ST.update(
    hang=dict(name="Dead Hang (kabėjimas)", sides=1,
              description="Pakibk ant skersinio pečių pločiu, rankos tiesios. Atpalaiduok pečius, leisk jiems pakilti "
                          "prie ausų, kūnas ilgas ir laisvas. Jei skersinis žemas, sulenk kelius. Kvėpuok ramiai: "
                          "tempia pažastis ir nugaros šonus.",
              focus="plačiausiesiems ir pečiams: rankos laisviau kyla aukštyn, pečiai atsipalaiduoja po traukimų"),
    eagle=dict(name="Eagle Arms (erelio rankos)", sides=2,
               description="Stovėk tiesiai. Sukryžiuok rankas prieš save, vieną alkūnę padėk ant kitos, dilbius apsuk "
                           "vieną apie kitą, kad delnai susiliestų. Kelk alkūnes iki pečių aukščio ir stumk jas nuo "
                           "savęs, pečiai žemyn. Kitoje pusėje viršuje kita alkūnė.",
               focus="viršutinei nugarai ir pečių galui: alkūnės lengviau susieina technikoje"),
    biceps=dict(name="Wall Biceps Stretch", sides=2,
                description="Stovėk šonu prie sienos. Ištiestą ranką atitrauk atgal pečių aukštyje ir delną padėk ant "
                            "sienos, nykštys žemyn. Lėtai suk krūtinę nuo sienos, kol tempia bicepsą ir peties priekį. "
                            "Petys žemai.",
                focus="bicepsui, krūtinei ir peties priekiui: rankos nebe kaip medžiai, laisvesnis smūgis"),
    bridge=dict(name="Bridge (tiltas)", sides=1,
                description="Gulėk ant nugaros, pėdos prie sėdmenų, delnai prie ausų, pirštai į pečius. Stumk klubus ir "
                            "krūtinę aukštyn, ištiesk rankas, galva tarp rankų, ir laikyk. Per sunku – kelk tik klubus, "
                            "pečiai lieka ant grindų. Skauda juosmenį – baik.",
                focus="visam kūno priekiui: krūtinė, pečiai ir klubai atsiveria"),
    frog=dict(name="Frog Stretch (varlė)", sides=1,
              description="Atsiremk dilbiais ir keliais, kelius plačiai išskėsk, keliai sulenkti 90°, pėdos į šonus, "
                          "vidinės jų pusės ant grindų. Lėtai stumk klubus atgal ir žemyn, kol tempia šlaunų vidų. Po "
                          "keliais pasidėk minkštai.",
              focus="pritraukiamiesiems ir klubams: šoniniam špagatui, yoko geri ir kiba dachi"),
    deep_squat=dict(name="Deep Squat Hold", sides=1, image="assets/W_deep_squat.webp",
                    description="Gilus pritūpimas, kulnai prie žemės, pėdos šiek tiek į šonus. Alkūnėmis švelniai stumk "
                                "kelius į šonus, krūtinė aukštai. Atsipalaiduok ir kvėpuok žemyn į klubus.",
                    focus="klubams ir kulkšnims: žemesnė, tvirtesnė stovėsena"),
)
UPPER_A = [("hang", 45), ("doorway", 45), ("biceps", 30), ("eagle", 30), ("cross_body", 30), ("triceps", 30),
           ("thread", 30), ("child", 45), ("wrist", 30)] + PELVIS
LOWER_B = [("hip_flexor", 45), ("pigeon", 45), ("hamstring", 45), ("butterfly", 45), ("straddle", 45),
           ("calf", 30)] + PELVIS
UPPER_C = [("hang", 45), ("bridge", 20), ("doorway", 45), ("eagle", 30), ("biceps", 30), ("cobra", 30),
           ("thread", 30), ("child", 45), ("wrist", 30)] + PELVIS
LOWER_D = [("deep_squat", 45), ("frog", 60), ("hip_flexor", 45), ("pigeon", 45), ("straddle", 60),
           ("hamstring", 45), ("butterfly", 45)] + PELVIS


def stretches(plan):
    return [{"id": f"S_{k}", "name": ST[k]["name"], "hold": hold, "sides": ST[k]["sides"],
             "image": ST[k].get("image", f"assets/S_{k}.webp"), "description": ST[k]["description"],
             "focus": ST[k]["focus"]} for k, hold in plan]


program = {
    "id": "bodyweight",
    "programName": "Karate Bodyweight 4x",
    "focus": "Savo kūnu + 1 sunkus pratimas: jėga be masės + lankstumas, 4 d./sav.",
    "goal": "Savo kūnu (skersinis, guma, kamuolys) + vienas sunkus štangos pratimas dienos pradžioje, kad neprarastum "
            "jėgos: 3 sunkūs setai po 3–5. 4 dienos po ~70 min. Jėga be masės: sunkios versijos ir "
            "mažai kartojimų, setą baik 1–2 kartojimais prieš nesėkmę, traukimo daugiau nei stūmimo. Kiekvienos "
            "dienos gale tempimas: viršaus dienomis krūtinė, pečiai ir rankos, kad alkūnės lengviau susieitų, kojų "
            "dienomis klubai ir špagatas. Silpnesnė pusė pirma ir gauna papildomą setą.",
    "days": [
        {"id": "A", "name": "A DIENA", "subtitle": "Viršus · jėga", "warmup": warmup_for("upper"), "exercises": A,
         "stretches": stretches(UPPER_A)},
        {"id": "B", "name": "B DIENA", "subtitle": "Apačia · spyriai", "warmup": warmup_for("lower"), "exercises": B,
         "stretches": stretches(LOWER_B)},
        {"id": "C", "name": "C DIENA", "subtitle": "Viršus · greitis", "warmup": warmup_for("upper"), "exercises": C,
         "stretches": stretches(UPPER_C)},
        {"id": "D", "name": "D DIENA", "subtitle": "Apačia · sprogstamumas", "warmup": warmup_for("lower"),
         "exercises": D, "stretches": stretches(LOWER_D)},
    ],
}


def main():
    for day in program["days"]:
        for e in day["exercises"]:
            for v in [e] + e.get("variants", []):
                if v["id"] not in HEAVY:
                    v["noWeight"] = True
                if v.get("startSide") and not v.get("bonusSets"):
                    v["sets"] = v["sets"] + BONUS_SETS
                    v["bonusSets"] = BONUS_SETS
    for src, dst, n in copies:
        rebadge(os.path.join(ROOT, "public", src), os.path.join(ROOT, "public", dst), n)
        print("copied", src, "->", dst, "#", n)
    images = [v["image"] for day in program["days"] for e in day["exercises"] for v in [e] + e.get("variants", [])]
    images += [s["image"] for day in program["days"] for s in day["stretches"] + day["warmup"]]
    missing = sorted({i for i in images if not os.path.exists(os.path.join(ROOT, "public", i))})
    assert not missing, ("missing pictures", missing)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(program, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("wrote", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
