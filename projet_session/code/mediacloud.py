import mediacloud.api, datetime as dt
mc = mediacloud.api.SearchApi("cb180bd005b1ec2531caa3595e9d092869131619")
print(mc.story_count('"Tumbler Ridge"', dt.date(2026, 2, 10), dt.date(2026, 3, 12),
                     collection_ids=[34411583]))

## Full script 
import mediacloud.api, datetime as dt, csv, time

mc = mediacloud.api.SearchApi("cb180bd005b1ec2531caa3595e9d092869131619")
CANADA = [34411583]

POL = '("terror attack" OR "terrorist attack" OR "act of terror" OR "acte terroriste" OR "attentat terroriste" OR "attaque terroriste" OR "hate crime" OR "crime haineux" OR "hate-motivated" OR "motivated by hate" OR "motivé par la haine" OR "islamophobic attack" OR "attaque islamophobe" OR "ideologically motivated" OR "politically motivated" OR "white supremacist" OR "far-right extremist" OR incel)'
ID  = '(muslim OR muslims OR musulman OR musulmans OR musulmane OR musulmanes OR indigenous OR autochtone OR autochtones OR "first nation" OR "first nations" OR "premières nations" OR immigrant OR immigrants OR refugee OR refugees OR réfugié OR réfugiés)'
M   = '(tuerie OR massacre OR "mass shooting" OR "mass killing" OR victims OR victimes OR killed OR morts)'

evenements = [
 ("Quebec City, Quebec", "2017-01-29", '(Quebec OR Québec) AND (mosque OR mosquée) AND (shooting OR fusillade OR attack OR attentat)'),
 ("Calgary", "2017-07-10", f'Calgary AND (homicide OR homicides OR meurtre OR meurtres OR killings OR shooting OR fusillade) AND {M}'),
 ("Toronto, Ontario", "2018-04-23", 'Toronto AND ("van attack" OR camionnette OR fourgonnette OR Minassian)'),
 ("Fredericton", "2018-08-10", f'Fredericton AND (shooting OR fusillade) AND {M}'),
 ("Penticton", "2019-04-15", f'Penticton AND (shooting OR fusillade) AND {M}'),
 ("Multiple locations, Nova Scotia", "2020-04-18", 'Portapique OR ("Nova Scotia" AND ("mass shooting" OR rampage OR tuerie))'),
 ("Oshawa", "2020-09-04", f'Oshawa AND (shooting OR fusillade OR homicide OR homicides) AND {M}'),
 ("London, Ontario", "2021-06-06", 'London AND Ontario AND (truck OR pickup OR camionnette) AND (family OR famille)'),
 ("James Smith Cree Nation and Weldon, Saskatchewan", "2022-09-04", '"James Smith" AND (Cree OR crie OR Weldon) AND (stabbing OR stabbings OR poignardé OR poignardés OR attack OR attacks OR attaque OR attaques)'),
 ("Mississauga/Milton", "2022-09-12", f'(Mississauga OR Milton) AND (shooting OR fusillade) AND {M}'),
 ("Vaughan, Ontario", "2022-12-18", f'Vaughan AND (shooting OR fusillade) AND {M}'),
 ("Sault Ste. Marie", "2023-10-23", f'"Sault Ste. Marie" AND (shooting OR fusillade) AND {M}'),
 ("Winnipeg", "2023-11-26", f'Winnipeg AND (shooting OR fusillade OR "rooming house") AND {M}'),
 ("Ottawa, Ontario", "2024-03-06", 'Barrhaven AND (stabbing OR killings OR homicide OR homicides OR meurtre OR meurtres) AND (tuerie OR massacre OR "mass killing" OR victims OR victimes OR killed OR morts)'),
 ("Carry the Kettle Nakoda Nation", "2025-02-04", '"Carry the Kettle" AND (shooting OR fusillade OR homicide OR homicides OR killings OR killed OR morts)'),
 ("Vancouver, British Columbia", "2025-04-26", '("Lapu-Lapu" OR "Lapu Lapu") AND (vehicle OR SUV OR car OR voiture OR véhicule OR attack OR attaque OR killed OR morts)'),
 ("Tumbler Ridge, British Columbia", "2026-02-10", '"Tumbler Ridge" AND (shooting OR fusillade OR tuerie OR massacre OR victims OR victimes OR killed OR morts)'),
]

def compter(q, d0, d1):
    for attente in [0, 30, 60, 120]:
        time.sleep(attente)
        try:
            return mc.story_count(q, d0, d1, collection_ids=CANADA)
        except Exception as e:
            if "429" in str(e):
                print("   limite atteinte, on attend", attente * 2 or 30, "s...")
                continue
            raise
    return None
lignes = []
for lieu, debut, base in evenements:
    d0 = dt.date.fromisoformat(debut)
    d1 = d0 + dt.timedelta(days=30)
    res = {}
    for nom, q in [("articles", base), ("art_pol", f"({base}) AND {POL}"), ("art_id", f"({base}) AND {ID}")]:
        r = compter(q, d0, d1)
        res[nom] = r["relevant"] if r else None
        if r: res["total_collection"] = r["total"]
        time.sleep(10)
    lignes.append({"lieu": lieu, **res})
    print(lieu, res)


## Récupération des perdus
import mediacloud.api, datetime as dt, time, csv

mc = mediacloud.api.SearchApi("cb180bd005b1ec2531caa3595e9d092869131619")
CANADA = [34411583]
POL = '("terror attack" OR "terrorist attack" OR "act of terror" OR "acte terroriste" OR "attentat terroriste" OR "attaque terroriste" OR "hate crime" OR "crime haineux" OR "hate-motivated" OR "motivated by hate" OR "motivé par la haine" OR "islamophobic attack" OR "attaque islamophobe" OR "ideologically motivated" OR "politically motivated" OR "white supremacist" OR "far-right extremist" OR incel)'
ID  = '(muslim OR muslims OR musulman OR musulmans OR musulmane OR musulmanes OR indigenous OR autochtone OR autochtones OR "first nation" OR "first nations" OR "premières nations" OR immigrant OR immigrants OR refugee OR refugees OR réfugié OR réfugiés)'
M   = '(tuerie OR massacre OR "mass shooting" OR "mass killing" OR victims OR victimes OR killed OR morts)'

def compter(q, d0, d1):
    for attente in [0, 30, 60, 120]:
        time.sleep(attente)
        try:
            return mc.story_count(q, d0, d1, collection_ids=CANADA)
        except Exception as e:
            print("   erreur, on réessaie :", str(e)[:60])
    return None

# (lieu, date, requête de base, quelles requêtes relancer)
a_refaire = [
 ("Calgary", "2017-07-10", f'Calgary AND (homicide OR homicides OR meurtre OR meurtres OR killings OR shooting OR fusillade) AND {M}', ["art_id"]),
 ("Sault Ste. Marie", "2023-10-23", f'"Sault Ste. Marie" AND (shooting OR fusillade) AND {M}', ["articles", "art_pol", "art_id"]),
 ("Winnipeg", "2023-11-26", f'Winnipeg AND (shooting OR fusillade OR "rooming house") AND {M}', ["articles", "art_pol", "art_id"]),
 ("Ottawa, Ontario", "2024-03-06", 'Barrhaven AND (stabbing OR killings OR homicide OR homicides OR meurtre OR meurtres) AND (tuerie OR massacre OR "mass killing" OR victims OR victimes OR killed OR morts)', ["articles", "art_pol", "art_id"]),
 ("Carry the Kettle Nakoda Nation", "2025-02-04", '"Carry the Kettle" AND (shooting OR fusillade OR homicide OR homicides OR killings OR killed OR morts)', ["articles", "art_pol", "art_id"]),
 ("Vancouver, British Columbia", "2025-04-26", '("Lapu-Lapu" OR "Lapu Lapu") AND (vehicle OR SUV OR car OR voiture OR véhicule OR attack OR attaque OR killed OR morts)', ["articles", "art_pol", "art_id"]),
 ("Tumbler Ridge, British Columbia", "2026-02-10", '"Tumbler Ridge" AND (shooting OR fusillade OR tuerie OR massacre OR victims OR victimes OR killed OR morts)', ["articles"]),
]

with open("projet_session/data/raw/mediacloud_relance.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["lieu", "requete", "compte", "total_collection"])
    for lieu, debut, base, quoi in a_refaire:
        d0 = dt.date.fromisoformat(debut); d1 = d0 + dt.timedelta(days=30)
        qs = {"articles": base, "art_pol": f"({base}) AND {POL}", "art_id": f"({base}) AND {ID}"}
        for nom in quoi:
            r = compter(qs[nom], d0, d1)
            ligne = [lieu, nom, r["relevant"] if r else None, r["total"] if r else None]
            w.writerow(ligne); f.flush()
            print(ligne)
            time.sleep(15)


## Enlever CTV News (artefact)
d0, d1 = dt.date(2022, 9, 4), dt.date(2022, 10, 4)
q = '"James Smith" AND (Cree OR crie OR Weldon) AND (stabbing OR stabbings OR poignardé OR poignardés OR attack OR attacks OR attaque OR attaques)'
src = mc.sources(q, d0, d1, collection_ids=CANADA)
print(src[:5])


## Rerun sans CTVNews 
import mediacloud.api, datetime as dt, time, csv

mc = mediacloud.api.SearchApi("cb180bd005b1ec2531caa3595e9d092869131619")
CANADA = [34411583]
POL = '("terror attack" OR "terrorist attack" OR "act of terror" OR "acte terroriste" OR "attentat terroriste" OR "attaque terroriste" OR "hate crime" OR "crime haineux" OR "hate-motivated" OR "motivated by hate" OR "motivé par la haine" OR "islamophobic attack" OR "attaque islamophobe" OR "ideologically motivated" OR "politically motivated" OR "white supremacist" OR "far-right extremist" OR incel)'
ID  = '(muslim OR muslims OR musulman OR musulmans OR musulmane OR musulmanes OR indigenous OR autochtone OR autochtones OR "first nation" OR "first nations" OR "premières nations" OR immigrant OR immigrants OR refugee OR refugees OR réfugié OR réfugiés)'
M   = '(tuerie OR massacre OR "mass shooting" OR "mass killing" OR victims OR victimes OR killed OR morts)'

evenements = [
 ("Quebec City, Quebec", "2017-01-29", '(Quebec OR Québec) AND (mosque OR mosquée) AND (shooting OR fusillade OR attack OR attentat)'),
 ("Calgary", "2017-07-10", f'Calgary AND (homicide OR homicides OR meurtre OR meurtres OR killings OR shooting OR fusillade) AND {M}'),
 ("Toronto, Ontario", "2018-04-23", 'Toronto AND ("van attack" OR camionnette OR fourgonnette OR Minassian)'),
 ("Fredericton", "2018-08-10", f'Fredericton AND (shooting OR fusillade) AND {M}'),
 ("Penticton", "2019-04-15", f'Penticton AND (shooting OR fusillade) AND {M}'),
 ("Multiple locations, Nova Scotia", "2020-04-18", 'Portapique OR ("Nova Scotia" AND ("mass shooting" OR rampage OR tuerie))'),
 ("Oshawa", "2020-09-04", f'Oshawa AND (shooting OR fusillade OR homicide OR homicides) AND {M}'),
 ("London, Ontario", "2021-06-06", 'London AND Ontario AND (Afzaal OR "truck attack" OR "attaque au camion" OR (Muslim AND family) OR (musulmane AND famille))'),
 ("James Smith Cree Nation and Weldon, Saskatchewan", "2022-09-04", '"James Smith" AND (Cree OR crie OR Weldon) AND (stabbing OR stabbings OR poignardé OR poignardés OR attack OR attacks OR attaque OR attaques)'),
 ("Mississauga/Milton", "2022-09-12", f'(Mississauga OR Milton) AND (shooting OR fusillade) AND {M}'),
 ("Vaughan, Ontario", "2022-12-18", f'Vaughan AND (shooting OR fusillade) AND {M}'),
 ("Sault Ste. Marie", "2023-10-23", f'"Sault Ste. Marie" AND (shooting OR fusillade) AND {M}'),
 ("Winnipeg", "2023-11-26", f'Winnipeg AND (shooting OR fusillade OR "rooming house") AND {M}'),
 ("Ottawa, Ontario", "2024-03-06", 'Barrhaven AND (stabbing OR killings OR homicide OR homicides OR meurtre OR meurtres) AND (tuerie OR massacre OR "mass killing" OR victims OR victimes OR killed OR morts)'),
 ("Carry the Kettle Nakoda Nation", "2025-02-04", '"Carry the Kettle" AND (shooting OR fusillade OR homicide OR homicides OR killings OR killed OR morts)'),
 ("Vancouver, British Columbia", "2025-04-26", '("Lapu-Lapu" OR "Lapu Lapu") AND (vehicle OR SUV OR car OR voiture OR véhicule OR attack OR attaque OR killed OR morts)'),
 ("Tumbler Ridge, British Columbia", "2026-02-10", '"Tumbler Ridge" AND (shooting OR fusillade OR tuerie OR massacre OR victims OR victimes OR killed OR morts)'),
]

def essayer(fonction, *args, **kw):
    for attente in [0, 30, 60, 120]:
        time.sleep(attente)
        try:
            return fonction(*args, **kw)
        except Exception as e:
            print("   erreur, on réessaie :", str(e)[:70])
    return None

def compter_sans_ctv(q, d0, d1):
    r = essayer(mc.story_count, q, d0, d1, collection_ids=CANADA)
    time.sleep(8)
    s = essayer(mc.sources, q, d0, d1, collection_ids=CANADA)
    time.sleep(8)
    if r is None or s is None:
        return None, None, None
    ctv = sum(x["count"] for x in s if "ctvnews" in x["source"])
    return r["relevant"], ctv, r["total"]

with open("projet_session/data/raw/mediacloud_sans_ctv.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["lieu", "requete", "avec_ctv", "ctv", "sans_ctv", "total_collection"])
    for lieu, debut, base in evenements:
        d0 = dt.date.fromisoformat(debut); d1 = d0 + dt.timedelta(days=30)
        for nom, q in [("articles", base), ("art_pol", f"({base}) AND {POL}"), ("art_id", f"({base}) AND {ID}")]:
            avec, ctv, total = compter_sans_ctv(q, d0, d1)
            sans = avec - ctv if avec is not None else None
            ligne = [lieu, nom, avec, ctv, sans, total]
            w.writerow(ligne); f.flush()
            print(ligne)