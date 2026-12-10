"""Adds the cool-down stretches to src/data/programs/kyokushin-mix.json (idempotent: replaces existing ones).

A day: hips, hamstrings, adductors, calves (kicks, stances, after squats and jumps).
B day: chest, shoulders, triceps, thoracic rotation, wrists (punches, after presses and pulls).
C day: whole body.
Dumbbell Chest Stretch, 2 min (his ask, 2026-11-27): leads the B list (instead of the doorway stretch) and the C list.
make_hard_gym / make_karate_power copy these lists: hard-gym A + C, karate-power B + C.
Hips and pelvis (his ask, 2026-12-10): at karate he could not sit upright in the hurdler straddle, the left side
is worse. PELVIS (half saddle, 90/90 internal rotation, hurdler straddle on a pillow) ends EVERY day's list in all
four programs; make_bodyweight.py imports S and PELVIS for its own lists.
Pipeline: runs first (make_hard_gym / make_karate_power read these lists from the JSON); pictures of the three:
tools/draw_mobility.py.
"""
import json

PATH = r"D:\Kyokushin\src\data\programs\kyokushin-mix.json"

S = {
    "hip_flexor": dict(name="Kneeling Hip Flexor Stretch", sides=2,
                       description="Atsiklaupk ant vieno kelio, kita koja priekyje. Įtempk sėdmenį ir stumk klubus pirmyn, kol pajusi tempimą galinės kojos šlaunies priekyje. Tos pusės ranką kelk aukštyn.",
                       focus="aukštiems spyriams ir gilesnei stovėsenai, po pritūpimų"),
    "pigeon": dict(name="Pigeon Stretch", sides=2,
                   description="Priekinė koja sulenkta priešais tave, galinė ištiesta atgal. Klubai lygiai, lėtai leiskis žemyn ir kvėpuok į sėdmenį.",
                   focus="klubų sukimui: mawashi geri ir ura mawashi"),
    "hamstring": dict(name="Seated Hamstring Stretch", sides=1,
                      description="Sėdėk tiesiomis kojomis, pirštai į viršų. Lenkis pirmyn per klubus tiesia nugara ir siek pėdų, kol pajusi tempimą šlaunies gale.",
                      focus="mae geri ir kakato geri, po RDL"),
    "butterfly": dict(name="Butterfly Stretch", sides=1,
                      description="Sėdėk tiesia nugara, padus suglausk ir pritrauk pėdas arčiau savęs. Alkūnėmis švelniai spausk kelius žemyn.",
                      focus="yoko geri ir kiba dachi"),
    "straddle": dict(name="Straddle Stretch", sides=1,
                     description="Sėdėk kojas išskėtęs kuo plačiau, keliai į viršų. Lenkis pirmyn tiesia nugara, rankas slinkdamas grindimis."
                                 " Nugara linksta – sėsk ant pagalvės: dubuo pasisuka į priekį ir tempia ten, kur reikia.",
                     focus="šoniniam špagatui ir aukštiems spyriams"),
    "calf": dict(name="Wall Calf Stretch", sides=2,
                 description="Rankomis atsiremk į sieną, galinė koja tiesi, kulnas prie grindų. Lėtai stumk klubus link sienos.",
                 focus="blauzdoms ir Achilui po šuolių, judėjimui ant pirštų"),
    "doorway": dict(name="Doorway Chest Stretch", sides=1,
                    description="Dilbius padėk ant durų staktos, alkūnės pečių aukštyje. Ženk žingsnį pirmyn, kol pajusi tempimą krūtinėje.",
                    focus="krūtinei po spaudimų, laisvesniam smūgiui"),
    "db_chest": dict(name="Dumbbell Chest Stretch", sides=1,
                     description="Prieš paleisdamas laikmatį atsisėsk ant suolo galo, lengvi hanteliai (pradžiai ~4–6 kg) "
                                 "ant šlaunų. Atsigulk, iškelk hantelius virš krūtinės ir, alkūnes truputį sulenkęs, išskėsk "
                                 "rankas į šonus, šiek tiek žemiau pečių. Tada atsipalaiduok ir leisk hanteliams nusverti "
                                 "rankas žemyn, kol krūtinėje gerai tempia. Mentės prispaustos prie suolo, kvėpuok ramiai. "
                                 "Jei gelia peties priekyje, o ne tempia krūtinę, baik. Baigdamas sulenk alkūnes ir pakelk "
                                 "hantelius prie krūtinės.",
                     focus="krūtinei ir pečių priekiui po spaudimų ir smūgių: laisvesnis smūgis, pečiai nesisuka į priekį"),
    "cross_body": dict(name="Cross-Body Shoulder Stretch", sides=2,
                       description="Ištiestą ranką trauk per krūtinę, kita ranka prispausk ją ties alkūne. Petys žemai, ne prie ausies.",
                       focus="pečiams ir galinei deltai po traukimų"),
    "triceps": dict(name="Overhead Triceps Stretch", sides=2,
                    description="Pakelk ranką, sulenk alkūnę ir delną nuleisk už galvos. Kita ranka švelniai trauk alkūnę žemyn.",
                    focus="tricepsui po spaudimų ir smūgių"),
    "thread": dict(name="Thread the Needle", sides=2,
                   description="Atsiremk keturiomis. Vieną ranką pakišk po kūnu į kitą pusę ir nuleisk petį bei skruostą ant grindų, kita ranka siek lubų.",
                   focus="krūtinės ląstos sukimui: smūgiams ir blokams"),
    "child": dict(name="Child's Pose", sides=1,
                  description="Atsisėsk ant kulnų, kelius praskėsk ir ištiesk rankas toli pirmyn. Pasistumk rankomis į vieną, paskui į kitą šoną.",
                  focus="nugaros plačiausiesiems ir juosmeniui"),
    "wrist": dict(name="Kneeling Wrist Stretch", sides=1,
                  description="Atsiremk keturiomis, delnai ant grindų, pirštai atgal į kelius. Lėtai sėskis atgal, kol pajusi tempimą dilbiuose.",
                  focus="riešams ir dilbiams: smūgiams ir atsispaudimams ant kumščių"),
    "wgs": dict(name="World's Greatest Stretch", sides=2,
                description="Gilus įtūpstas, galinė koja tiesi. Ranką padėk prie priekinės pėdos, kitą kelk į lubas ir sukis krūtine į tą pusę.",
                focus="klubams ir krūtinės ląstai, visam kūnui"),
    "cobra": dict(name="Cobra Stretch", sides=1,
                  description="Gulėk ant pilvo, delnai po pečiais. Stumk krūtinę aukštyn, klubai lieka ant grindų, pečiai žemyn nuo ausų.",
                  focus="presui ir klubų lenkiamiesiems po pilvo pratimų"),
    # 2026-12-10: the three PELVIS stretches below
    "half_saddle": dict(name="Half Saddle (koja atgal)", sides=2,
                        description="Sėsk ant grindų: viena koja ištiesta priekyje, kita sulenkta atgal, pėda prie pat "
                                    "klubo, pirštai tiesiai atgal. Atsiremk delnais už nugaros ir lėtai lenkis atgal, kol "
                                    "tempia sulenktos kojos šlaunies priekį ir klubą. Sulenktos kojos kelis lieka ant "
                                    "žemės. Spaudžia kelį – pasidėk pagalvę po sėdmenimis ir mažiau lenkis. Pradėk "
                                    "kaire: ji kietesnė.",
                        focus="šlaunies priekiui ir klubui: tai sulenktos kojos pusė to karate tempimo"),
    "ir_9090": dict(name="90/90 Hip Stretch (vidinis sukimas)", sides=2,
                    description="Sėsk 90/90: priekinė koja sulenkta 90° priešais tave, galinė – 90° į šoną, pėda už "
                                "nugaros. Pasisuk į galinės kojos pusę, atsiremk delnais ir lėtai leisk galinį klubą link "
                                "grindų, kol tempia galinio klubo šoną. Nugara tiesi, nesispausk per jėgą. Pradėk, kai už "
                                "nugaros kairė koja.",
                    focus="klubo vidiniam sukimui: be jo koja atgal nesusilenkia ir dubuo nesėda tiesiai"),
    "hurdler": dict(name="Hurdler Straddle (ant pagalvės)", sides=2,
                    description="Tas pats karate tempimas, tik lengviau: sėsk ant sulankstytos pagalvės, kad klubai būtų "
                                "aukščiau už kelius. Viena koja sulenkta atgal (pėda prie klubo), kita ištiesta plačiai į "
                                "šoną, pirštai į viršų. Delnais atsiremk už nugaros ir sėdėk tiesia nugara – kol kas to "
                                "užtenka. Kai bus lengva, lenkis prie tiesios kojos, per vidurį ir prie sulenktos. Kas "
                                "savaitę pagalvę pažemink. Pradėk kaire.",
                    focus="dubeniui ir klubams: po kelių savaičių sėdėsi be pagalvės ir galėsi lenktis"),
}

# His ask 2026-12-10: these end EVERY day's list (upper-body days too) in all four programs, in this order.
PELVIS = [("half_saddle", 45), ("ir_9090", 45), ("hurdler", 60)]

DAYS = {
    "A": [("hip_flexor", 45), ("pigeon", 45), ("hamstring", 45), ("butterfly", 45), ("straddle", 45), ("calf", 30)] + PELVIS,
    "B": [("db_chest", 120), ("cross_body", 30), ("triceps", 30), ("thread", 30), ("child", 45), ("wrist", 30)] + PELVIS,
    "C": [("db_chest", 120), ("wgs", 30), ("hip_flexor", 30), ("pigeon", 30), ("hamstring", 45), ("cobra", 30),
          ("child", 45), ("straddle", 45)] + PELVIS,
}

def main():
    data = json.load(open(PATH, encoding="utf-8"))
    for day in data["days"]:
        plan = DAYS.get(day["id"], [])
        day["stretches"] = [
            {"id": f"S_{key}", "name": S[key]["name"], "hold": hold, "sides": S[key]["sides"],
             "image": f"assets/S_{key}.webp", "description": S[key]["description"], "focus": S[key]["focus"]}
            for key, hold in plan
        ]
        secs = sum((st["hold"] + 5) * st["sides"] for st in day["stretches"])
        print(day["id"], len(day["stretches"]), "stretches,", round(secs / 60, 1), "min")
    json.dump(data, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("unique stretches:", len(S))
    print("wrote", PATH)


if __name__ == "__main__":  # make_bodyweight.py imports S
    main()
