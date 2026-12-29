"""Applique le protocole de docs/protocole.md : python -m pointe.evaluer"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from pointe.variables import FUSEAU, SIMPLES, TOUTES, construire, hiver, meteo_par_jour

RACINE = Path(__file__).parent.parent
BRUT, RESULTATS = RACINE / "donnees" / "brut", RACINE / "resultats"
HIVERS = [2021, 2022, 2023, 2024]
REFERENCE = "degres_jours_et_jour"
METHODES = {
    "froid_seul": (["degres_jours"], LinearRegression),
    REFERENCE: (SIMPLES, LinearRegression),
    "ridge": (TOUTES, lambda: make_pipeline(StandardScaler(), RidgeCV(np.logspace(-2, 3, 20)))),
    "arbres": (
        TOUTES,
        lambda: HistGradientBoostingRegressor(
            max_iter=250, learning_rate=0.05, min_samples_leaf=12, random_state=0
        ),
    ),
}


def demande_max() -> pd.Series:
    d = pd.read_csv(BRUT / "demande.csv", encoding="utf-8-sig").dropna().drop_duplicates("date")
    heures = pd.Series(d["moyenne_mw"].to_numpy(), index=pd.to_datetime(d["date"], utc=True))
    heures = heures.sort_index().tz_convert(FUSEAU)
    groupes = heures.groupby(heures.index.tz_localize(None).normalize())
    return groupes.max()[groupes.count() >= 23]


def charger():
    observee = meteo_par_jour(json.loads((BRUT / "meteo.json").read_text()))
    prevue = {}
    for echeance in (2, 3):
        lots = [
            meteo_par_jour(json.loads(f.read_text()), f"temperature_2m_previous_day{echeance}")
            for f in sorted(BRUT.glob("prev_*.json"))
        ]
        meteo = pd.concat(lots)
        # La veille aussi est une prévision : à 6 h, la journée en cours n'est pas finie.
        prevue[echeance - 1] = construire(meteo)
    return demande_max(), construire(observee), prevue


def entrainer(nom: str, x: pd.DataFrame, y: pd.Series):
    colonnes, creer = METHODES[nom]
    return creer().fit(x[colonnes], y)


def prevoir(cible, observee, prevue, annee: int) -> pd.DataFrame:
    h = hiver(observee.index)
    appris = observee[(h > 0) & (h < annee)].dropna().index.intersection(cible.index)
    y = cible[appris]
    lignes = []
    for horizon, x in prevue.items():
        jours = x[hiver(x.index) == annee].dropna().index.intersection(cible.index)
        base = {"horizon": horizon, "hiver": annee, "reel": cible[jours]}
        base |= {"seuil_moyen": y.quantile(0.7), "seuil_eleve": y.quantile(0.9)}
        for nom, (colonnes, _) in METHODES.items():
            base[nom] = entrainer(nom, observee.loc[appris], y).predict(x.loc[jours, colonnes])
        lignes.append(pd.DataFrame(base, index=jours))
    return pd.concat(lignes).rename_axis("date").reset_index()


def mesures(p: pd.DataFrame, nom: str) -> dict:
    eleve, annonce = p["reel"] > p["seuil_eleve"], p[nom] > p["seuil_eleve"]
    froids = p[nom].notna() & (p["reel"] > p["seuil_moyen"])
    ecart = (p[nom] - p["reel"]).abs()
    return {
        "jours": len(p),
        "erreur_mw": round(ecart.mean()),
        "erreur_jours_charges_mw": round(ecart[froids].mean()),
        "biais_mw": round((p[nom] - p["reel"]).mean()),
        "jours_eleves": int(eleve.sum()),
        "vus": int((eleve & annonce).sum()),
        "manques": int((eleve & ~annonce).sum()),
        "fausses_alertes": int((~eleve & annonce).sum()),
    }


def gain(p: pd.DataFrame, nom: str, tirages: int = 5000) -> dict:
    """Baisse de l'erreur par rapport à la référence, avec un tirage par blocs d'une semaine."""
    reference, modele = ((p[n] - p["reel"]).abs() for n in (REFERENCE, nom))
    blocs = p["date"].dt.strftime("%G-%V")
    sommes = pd.DataFrame({"r": reference, "m": modele}).groupby(blocs).sum().to_numpy()
    choix = np.random.default_rng(0).integers(len(sommes), size=(tirages, len(sommes)))
    r, m = sommes[choix].sum(axis=1).T
    bas, haut = np.percentile(1 - m / r, [2.5, 97.5])
    return {
        "gain": round(1 - modele.sum() / reference.sum(), 4),
        "bas": round(bas, 4),
        "haut": round(haut, 4),
    }


def evaluer(p: pd.DataFrame) -> dict:
    demain = p[p["horizon"] == 1]
    bilan = {"tableau": [], "comparaison": {}}
    for nom in METHODES:
        for horizon in (1, 2):
            q = p[p["horizon"] == horizon]
            bilan["tableau"].append(
                {"methode": nom, "horizon": horizon, "hiver": "tous"} | mesures(q, nom)
            )
            for annee, r in q.groupby("hiver"):
                bilan["tableau"].append(
                    {"methode": nom, "horizon": horizon, "hiver": int(annee)} | mesures(r, nom)
                )
    for nom in ("ridge", "arbres"):
        g = gain(demain, nom)
        gagnes = sum(
            mesures(r, nom)["erreur_mw"] < mesures(r, REFERENCE)["erreur_mw"]
            for _, r in demain.groupby("hiver")
        )
        manques = mesures(demain, nom)["manques"] <= mesures(demain, REFERENCE)["manques"]
        retenu = g["gain"] >= 0.05 and g["bas"] > 0 and gagnes >= 3 and manques
        bilan["comparaison"][nom] = g | {
            "hivers_gagnes": gagnes,
            "pas_plus_de_manques": bool(manques),
            "accepte": bool(retenu),
        }
    acceptes = [n for n, c in bilan["comparaison"].items() if c["accepte"]]
    bilan["methode"] = max(
        acceptes, key=lambda n: bilan["comparaison"][n]["gain"], default=REFERENCE
    )
    return bilan


if __name__ == "__main__":
    donnees = charger()
    previsions = pd.concat([prevoir(*donnees, a) for a in HIVERS], ignore_index=True)
    bilan = evaluer(previsions)
    RESULTATS.mkdir(exist_ok=True)
    previsions.round(0).to_csv(RESULTATS / "previsions.csv", index=False, lineterminator="\n")
    texte = json.dumps(bilan, ensure_ascii=False, indent=1)
    (RESULTATS / "evaluation.json").write_text(texte + "\n", encoding="utf-8")
    tableau = pd.DataFrame(bilan["tableau"])
    print(tableau[tableau["hiver"] == "tous"].to_string(index=False))
    print(
        tableau[tableau["horizon"] == 1].pivot(index="methode", columns="hiver", values="erreur_mw")
    )
    print(json.dumps(bilan["comparaison"], indent=1), "\nméthode retenue :", bilan["methode"])
