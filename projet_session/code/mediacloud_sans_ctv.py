import mediacloud.api, datetime as dt, time, csv

mc = mediacloud.api.SearchApi("TOKEN")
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