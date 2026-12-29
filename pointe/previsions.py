"""Calcule les prévisions à partir de la météo en direct."""

import json
from functools import cache
from pathlib import Path

import httpx
import pandas as pd

from pointe.variables import FUSEAU, VILLES, construire, hiver, meteo_par_jour

RESULTATS = Path(__file__).parent.parent / "resultats"
METEO = "https://api.open-meteo.com/v1/forecast"
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


@cache
def modele() -> dict:
    return json.loads((RESULTATS / "modele.json").read_text(encoding="utf-8"))


def niveau(mw: float) -> str:
    m = modele()
    if mw > m["seuil_eleve"]:
        return "élevé"
    return "moyen" if mw > m["seuil_moyen"] else "faible"


def calculer(x: pd.Series, methode: str) -> float:
    m = modele()["methodes"][methode]
    return m["constante"] + sum(poids * float(x[nom]) for nom, poids in m["poids"].items())


def raison(x: pd.Series) -> str:
    t = float(x["t_moy"])
    froid = (
        "Froid intense"
        if t <= -15
        else "Grand froid"
        if t <= -8
        else "Froid"
        if t <= 0
        else "Temps doux"
    )
    if x["conge"]:
        jour = "congé de Pâques" if x.name.month in (3, 4) else "période des fêtes"
    else:
        jour = "fin de semaine" if x.name.dayofweek >= 5 else "jour de semaine"
    degres = str(round(t)).replace("-", "−")
    return f"{froid} ({degres} °C en moyenne), {jour}"


def estimer(x: pd.Series, methode: str, horizon: int) -> dict:
    mw = calculer(x, methode)
    bas, haut = modele()["methodes"][methode]["marges"][str(horizon)]
    return {
        "methode": methode,
        "max_mw": round(mw),
        "bas_mw": round(mw + bas),
        "haut_mw": round(mw + haut),
        "niveau": niveau(mw),
    }


def chercher_meteo() -> list[dict]:
    parametres = {
        "latitude": ",".join(str(la) for la, _ in VILLES.values()),
        "longitude": ",".join(str(lo) for _, lo in VILLES.values()),
        "hourly": "temperature_2m",
        "past_days": 2,
        "forecast_days": 5,
        "timezone": "GMT",
    }
    reponse = httpx.get(METEO, params=parametres, timeout=15)
    reponse.raise_for_status()
    return reponse.json()


def prevoir(villes: list[dict], maintenant: pd.Timestamp) -> list[dict]:
    """Prévisions pour demain et après-demain, par les deux méthodes."""
    x = construire(meteo_par_jour(villes))
    aujourdhui = maintenant.tz_convert(FUSEAU).tz_localize(None).normalize()
    m = modele()
    lignes = []
    for horizon in (1, 2):
        date = aujourdhui + pd.Timedelta(days=horizon)
        if date not in x.index or x.loc[date].isna().any():
            raise ValueError("La météo reçue est incomplète.")
        jour = x.loc[date]
        lignes.append(
            {
                "date": f"{date:%Y-%m-%d}",
                "jour": JOURS[date.dayofweek],
                "horizon": horizon,
                "en_saison": bool(hiver(x.index[x.index == date])[0]),
                "temperature": round(float(jour["t_moy"]), 1),
                "raison": raison(jour),
                "principale": estimer(jour, m["principale"], horizon),
                "comparee": estimer(jour, m["comparee"], horizon),
            }
        )
    return lignes


def simuler(temperature: float, date: pd.Timestamp) -> dict:
    """Une journée imaginaire : l'écart habituel entre nuit et jour, une veille aussi froide."""
    meteo = pd.DataFrame(
        {"t_moy": temperature, "t_min": temperature - 4, "t_max": temperature + 4}, index=[date]
    )
    x = construire(meteo, veille=pd.Series([temperature])).iloc[0]
    return {"raison": raison(x)} | estimer(x, modele()["principale"], 1)
