"""Adds the exercise variants to src/data/programs/kyokushin-mix.json (idempotent: replaces existing variants).

Main lifts (Back Squat, Bench Press, Trap-Bar Deadlift, Push Press) keep no variants on purpose,
so their weights stay comparable from week to week.

V2 (2026-12-10, his ask): a second variant put FIRST, before the one in V (the app rotates base -> variant 1 ->
variant 2). Its id and picture end in "v2" (C1v2, C_1v2.webp), so the old variant keeps its id "C1v" and with it the
weights history. Sets and rest are those of the exercise it belongs to. make_karate_power, make_hard_gym and
make_bodyweight reuse it by id. Picture: tools/draw_mobility.py.
"""
import json

PATH = r"D:\Kyokushin\src\data\programs\kyokushin-mix.json"

V = {
    "A1": dict(name="Broad Jump", tag="į tolį", sets=4, reps="3", restSeconds=75,
               description="Stovėk pėdų plotyje, mostelk rankomis atgal ir sprogstamai šok kuo toliau į priekį. Nusileisk minkštai ant abiejų kojų sulenktais keliais ir sustok 1–2 s.",
               focus="Maksimalus atstumas, minkštas nusileidimas."),
    "A3": dict(name="Single-Leg RDL (kettlebell)", tag="viena koja", sets=3, reps="8 / koja", restSeconds=90,
               description="Kettlebell laikyk priešingoje rankoje nei atraminė koja. Lenkis per klubą ir laisvą koją kelk atgal, kol liemuo beveik lygiagretus grindims, tada grįžk spausdamas sėdmenį.",
               focus="Tiesi nugara, klubai lygiai, pusiausvyra."),
    "A4": dict(name="Goblet Reverse Lunge", tag="kettlebell, atgal", sets=3, reps="8 / koja", restSeconds=90,
               description="Kettlebell laikyk prie krūtinės. Ženk viena koja atgal ir leiskis, kol galinis kelis beveik paliečia grindis, tada stumkis priekine koja į pradinę padėtį.",
               focus="Liemuo vertikalus, priekinis kelis stabilus."),
    "A5": dict(name="Split Squat Jump", tag="šuoliai", sets=3, reps="5 / koja", restSeconds=75,
               description="Įtūpstas, priekinis kelis virš pėdos. Sprogstamai šok aukštyn, ore sukeisk kojas ir nusileisk į įtūpstą su kita koja priekyje.",
               focus="Greitis ir minkštas nusileidimas."),
    "A6": dict(name="Single-Leg Calf Raise", tag="viena koja", sets=3, reps="10–12 / koja", restSeconds=60,
               description="Stovėk viena koja ant pakylos krašto, hantelį laikyk toje pačioje pusėje, kita ranka prisilaikyk. Lėtai nusileisk žemyn ir stipriai kilk ant pirštų.",
               focus="Pilna amplitudė, pauzė viršuje."),
    "A7": dict(name="Reverse Crunch (ant suolo)", tag="ant suolo", sets=3, reps="12–15", restSeconds=60,
               description="Gulėk ant suolo ir rankomis laikykis už jo galo virš galvos. Sulenktus kelius trauk link krūtinės, kol dubuo atsikelia nuo suolo, ir lėtai nuleisk.",
               focus="Judesį daro presas, ne inercija."),
    "A8": dict(name="Half-Kneeling Pallof Press (guma)", tag="su guma, klūpint", sets=3, reps="10 / pusė", restSeconds=50,
               description="Klūpėk ant vieno kelio šonu į gumos tvirtinimą. Spausk rankas tiesiai priešais save, sulaikyk 2 s ir neleisk liemeniui pasisukti.",
               focus="Anti-rotation, dubuo stabilus."),
    "A9": dict(name="Weighted Crunch", tag="su svoriu", sets=3, reps="12–15", restSeconds=45,
               description="Kaip įprastas crunch, tik ant krūtinės laikyk svorio diską ar hantelį. Kelk pečius kontroliuotai ir lėtai leiskis.",
               focus="Trumpa amplitudė, kontrolė."),
    "B1": dict(name="Landmine Rotation", tag="landmine", sets=4, reps="5 / pusė", restSeconds=75,
               description="Vienas štangos galas įremtas į kampą ar landmine laikiklį, kitą laikyk abiem rankomis prieš save. Sukdamas klubus ir galinę pėdą lanku nuleisk galą prie vieno klubo, tada per viršų – prie kito. Rankos beveik tiesios, judesys iš klubų, ne iš rankų.",
               focus="Sukimo jėga iš pėdų ir klubų, kaip smūgyje."),  # 2026-11-24: was the banded rotational punch
    "B3": dict(name="Band-Assisted Pull-Ups", tag="su guma", sets=4, reps="8–10", restSeconds=90,
               description="Gumos kilpą permesk per skersinį ir perkišk per save, į apačią įstatyk kelį ar pėdą. Prisitrauk iki smakro virš skersinio ir lėtai, pilnai nusileisk. Guma leidžia daugiau kartojimų nei paprasti prisitraukimai: kai lengvai padarai 10, imk plonesnę gumą.",
               focus="Daugiau kartojimų nugarai: mentės žemyn, be siūbavimo."),
    "B4": dict(name="Half-Kneeling Kettlebell Press", tag="kettlebell, klūpint", sets=3, reps="6–8 / ranka", restSeconds=90,
               description="Klūpėk ant vieno kelio, kettlebell laikyk prie peties tos pusės, kur kelis ant žemės. Spausk tiesiai virš galvos, liemuo nekliba.",
               focus="Įtemptas presas ir sėdmuo."),
    "B5": dict(name="Landmine Row", tag="landmine", sets=3, reps="8–10", restSeconds=90,
               description="Štangos galą įstatyk į landmine arba į kampą, ant kito galo uždėk diskus. Atsistok apžergęs štangą veidu į tvirtinimą, pasilenk tiesia nugara ir suimk štangos galą abiem rankomis po diskais (arba V rankena). Trauk prie apatinės krūtinės, viršuje suspausk mentes, lėtai nuleisk.",
               focus="Viršutinė nugara kaip troso traukime, tik su štanga."),
    "B6": dict(name="Banded Explosive Push-Ups", tag="su guma", sets=3, reps="5", restSeconds=75,
               description="Gumą permesk per nugarą ir prispausk delnais prie grindų. Leiskis kontroliuotai ir sprogstamai stumkis aukštyn prieš gumos pasipriešinimą.",
               focus="Greitas stūmimas, ne iki failure."),
    "B7": dict(name="Band Pull-Apart", tag="su guma", sets=3, reps="15–20", restSeconds=60,
               description="Ištiestomis rankomis laikyk gumą priešais krūtinę. Tempk ją į šonus, kol guma paliečia krūtinę, suspausk mentes ir lėtai grąžink.",
               focus="Galinė delta ir mentės."),
    "B8": dict(name="Low-to-High Chop (kettlebell)", tag="iš apačios į viršų", sets=3, reps="10 / pusė", restSeconds=60,
               description="Kettlebell abiem rankomis prie išorinės kairio kelio pusės, lengvas pritūpimas. Sukdamas klubus ir liemenį kelk jį įstrižai per kūną virš dešinio peties, galinė pėda pasisuka kartu. Lėtai grąžink tuo pačiu keliu.",
               focus="Rotacija iš klubų, rankos tik laiko svorį."),
    "B9": dict(name="Side Plank", tag="šoninė", sets=3, reps="40 s / pusė", restSeconds=45, seconds=40, sides=2,
               description="Atsiremk į dilbį ir pėdos šoną, kūnas tiesus nuo galvos iki kulnų. Klubai aukštai, neleisk jiems nukristi.",
               focus="Tiesi linija, įtemptas šonas."),
    "C1": dict(name="Dumbbell Jump Squat", tag="su hanteliais", sets=4, reps="3", restSeconds=75,
               description="Laikyk lengvus hantelius šonuose. Pritūpk negiliai, sprogstamai šok aukštyn ir nusileisk minkštai.",
               focus="Lengvas svoris, maksimalus greitis."),
    "C4": dict(name="Lateral Lunge", tag="į šoną", sets=3, reps="8 / koja", restSeconds=90,
               description="Kettlebell laikyk prie krūtinės. Ženk plačiai į šoną ir leiskis ant tos kojos, kita lieka tiesi, tada stumkis atgal.",
               focus="Visa pėda ant žemės, nugara tiesi."),
    "C5": dict(name="Neutral-Grip Pull-Ups", tag="lygiagretus suėmimas", sets=3, reps="6–10", restSeconds=90,
               description="Suimk lygiagrečias rankenas delnais vienas į kitą. Prisitrauk, kol smakras virš rankenų, ir pilnai nusileisk.",
               focus="Pilna amplitudė, be siūbavimo."),
    "C6": dict(name="Rotational Med Ball Slam", tag="į šoną", sets=4, reps="5 / pusė", restSeconds=60,
               description="Pakelk kamuolį virš galvos ir sukdamas liemenį trenk jį įstrižai į grindis šalia pėdos. Keisk puses.",
               focus="Sprogstamai, jėga iš liemens."),
    "C7": dict(name="Plank Shoulder Taps", tag="be svorio", sets=3, reps="10 / pusė", restSeconds=60,
               description="Aukšta planka ant ištiestų rankų, pėdos šiek tiek plačiau nei klubai. Lėtai pakelk vieną ranką ir paliesk priešingą petį, tada kitą. Klubai nesisuka ir nesisupa. Per sunku: pėdas statyk plačiau.",
               focus="Pilvas laiko kūną nejudantį, jokio svorio rankose."),
    "C8": dict(name="Dead Bug", tag="ant nugaros", sets=3, reps="8 / pusė", restSeconds=60,
               description="Gulėk ant nugaros, rankos į viršų, keliai virš klubų. Lėtai tiesk priešingą ranką ir koją link grindų, juosmuo prispaustas, ir grįžk.",
               focus="Juosmuo prispaustas prie grindų."),
    "C9": dict(name="Russian Twist", tag="su kamuoliu", sets=3, reps="12 / pusė", restSeconds=45,
               description="Sėdėk atsilošęs, kojos pakeltos arba ant grindų. Kamuolį sukdamas liemenį lietink prie grindų tai vienoje, tai kitoje pusėje.",
               focus="Sukimas iš liemens, nugara tiesi."),
}

V2 = {
    "C1": dict(name="Prisoner Jump Squat", tag="rankos už galvos", reps="5",
               description="Sunerk pirštus ant pakaušio, alkūnės į šonus, krūtinė aukštai. Pritūpk iki šlaunų "
                           "lygiagrečiai su grindimis ir iš apačios sprogstamai šok aukštyn, rankų nuo galvos "
                           "neatitrauk. Nusileisk minkštai ant pėdų priekio, keliai virš pirštų, ir iškart kitas šuolis.",
               focus="Kojų sprogstamumas be rankų mosto: visą šuolį daro kojos ir korpusas – greitesnis spyris ir "
                     "įėjimas. Rampage Jackson pratimas."),
}

data = json.load(open(PATH, encoding="utf-8"))
added = 0
for day in data["days"]:
    for ex in day["exercises"]:
        ex.pop("variants", None)
        v = V.get(ex["id"])
        if not v:
            continue
        n = ex["id"][1:]
        variant = {"id": ex["id"] + "v", "name": v["name"], "tag": v["tag"], "sets": v["sets"], "reps": v["reps"],
                   "restSeconds": v["restSeconds"], "image": f"assets/{day['id']}_{n}v.webp",
                   "description": v["description"], "focus": v["focus"]}
        variant.update({k: v[k] for k in ("seconds", "sides") if k in v})  # timed variants (Side Plank)
        ex["variants"] = [variant]
        added += 1
        v2 = V2.get(ex["id"])
        if v2:  # first, before the variant above
            ex["variants"].insert(0, {"id": ex["id"] + "v2", "name": v2["name"], "tag": v2["tag"], "sets": ex["sets"],
                                      "reps": v2["reps"], "restSeconds": ex["restSeconds"],
                                      "image": f"assets/{day['id']}_{n}v2.webp", "description": v2["description"],
                                      "focus": v2["focus"], "noWeight": True})
            added += 1
json.dump(data, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("variants added:", added)
print("wrote", PATH)
print("without variants:", [e["name"] for d in data["days"] for e in d["exercises"] if "variants" not in e])
