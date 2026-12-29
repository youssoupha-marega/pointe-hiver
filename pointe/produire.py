"""Prépare les fichiers lus par l'API : python -m pointe.produire"""

import json

import numpy as np
import pandas as pd

from pointe.evaluer import (
    HIVERS,
    METHODES,
    REFERENCE,
    RESULTATS,
    charger,
    entrainer,
    mesures,
    prevoir,
)
from pointe.variables import hiver

CHALLENGER = "ridge"
EN_DIRECT = (REFERENCE, CHALLENGER)


def droite(nom: str, modele) -> dict:
    """Les deux méthodes sont linéaires : quelques nombres suffisent pour prévoir."""
    colonnes = METHODES[nom][0]
    if hasattr(modele, "steps"):
        echelle, ridge = modele[0], modele[-1]
        poids = ridge.coef_ / echelle.scale_
        constante = ridge.intercept_ - poids @ echelle.mean_
    else:
        poids, constante = modele.coef_, modele.intercept_
    return {
        "constante": float(constante),
        "poids": dict(zip(colonnes, map(float, poids), strict=True)),
    }


def marges(p: pd.DataFrame, nom: str) -> list[float]:
    """Écarts entre réalité et prévision qui encadrent 80 % des jours passés."""
    return [float(v) for v in np.percentile(p["reel"] - p[nom], [10, 90])]


def couverture(p: pd.DataFrame, nom: str) -> float:
    """Part des jours dans la fourchette, calculée avec les seules erreurs des hivers d'avant."""
    dedans = []
    for annee in HIVERS[1:]:
        bas, haut = marges(p[p["hiver"] < annee], nom)
        q = p[p["hiver"] == annee]
        dedans.append((q["reel"] - q[nom]).between(bas, haut))
    return round(float(pd.concat(dedans).mean()), 3)


if __name__ == "__main__":
    cible, observee, prevue = charger()
    passe = pd.concat([prevoir(cible, observee, prevue, a) for a in HIVERS], ignore_index=True)
    final = prevoir(cible, observee, prevue, 2025)
    h = hiver(observee.index)
    appris = observee[h > 0].dropna().index.intersection(cible.index)
    y = cible[appris]
    modele = {
        "appris_du": f"{appris.min():%Y-%m-%d}",
        "appris_au": f"{appris.max():%Y-%m-%d}",
        "jours_appris": len(appris),
        "seuil_moyen": round(float(y.quantile(0.7))),
        "seuil_eleve": round(float(y.quantile(0.9))),
        "ecart_meteo_c": {
            e: round(float((x["t_moy"] - observee["t_moy"]).abs().mean()), 2)
            for e, x in prevue.items()
        },
        "principale": REFERENCE,
        "comparee": CHALLENGER,
        "methodes": {},
    }
    controle = {}
    for nom in EN_DIRECT:
        ajuste = entrainer(nom, observee.loc[appris], y)
        d = droite(nom, ajuste)
        colonnes = METHODES[nom][0]
        x = observee.loc[appris, colonnes]
        ecart = np.abs(ajuste.predict(x) - (x @ pd.Series(d["poids"]) + d["constante"])).max()
        assert ecart < 0.01, ecart
        modele["methodes"][nom] = d | {
            "marges": {e: marges(passe[passe["horizon"] == e], nom) for e in (1, 2)},
            "couverture": {e: couverture(passe[passe["horizon"] == e], nom) for e in (1, 2)},
        }
        controle[nom] = {e: mesures(final[final["horizon"] == e], nom) for e in (1, 2)}
    for fichier, contenu in (("modele.json", modele), ("controle_final.json", controle)):
        texte = json.dumps(contenu, ensure_ascii=False, indent=1)
        (RESULTATS / fichier).write_text(texte + "\n", encoding="utf-8")
    tout = pd.concat([passe, final], ignore_index=True)
    tout = tout.merge(
        prevue[1][["t_moy"]].rename(columns={"t_moy": "temperature"}),
        left_on="date",
        right_index=True,
    )
    colonnes = [
        "date",
        "horizon",
        "hiver",
        "reel",
        "seuil_moyen",
        "seuil_eleve",
        *EN_DIRECT,
        "temperature",
    ]
    tout[colonnes].round(1).to_csv(RESULTATS / "previsions.csv", index=False, lineterminator="\n")
    print(json.dumps(controle, indent=1), json.dumps(modele, indent=1, ensure_ascii=False))
