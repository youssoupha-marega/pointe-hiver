"""Transforme la météo et le calendrier en variables pour la prévision."""

from datetime import date, timedelta

import numpy as np
import pandas as pd

FUSEAU = "America/Toronto"
# Montréal, Québec, Sherbrooke : poids approximatifs selon la population de chaque région.
VILLES = {"Montréal": (45.51, -73.57), "Québec": (46.81, -71.21), "Sherbrooke": (45.40, -71.89)}
POIDS = np.array([0.75, 0.18, 0.07])
CONFORT = 16  # en dessous de cette température moyenne, on commence à chauffer

SIMPLES = ["degres_jours", *[f"jour_{j}" for j in range(6)], "conge"]
TOUTES = [*SIMPLES, "t_min", "t_max", "froid_veille", "tendance", "saison_sin", "saison_cos"]


def paques(annee: int) -> date:
    a, b, c = annee % 19, annee // 100, annee % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    mois, jour = divmod(h + k - 7 * m + 114, 31)
    return date(annee, mois, jour + 1)


def est_conge(jour: date) -> bool:
    """Fêtes de fin d'année et congé de Pâques."""
    if (jour.month, jour.day) >= (12, 24) or (jour.month, jour.day) <= (1, 2):
        return True
    return jour in (paques(jour.year) - timedelta(days=2), paques(jour.year) + timedelta(days=1))


def meteo_par_jour(villes: list[dict], variable: str = "temperature_2m") -> pd.DataFrame:
    """Résume la température horaire (UTC) des villes en une ligne par jour de Montréal."""
    series = []
    for ville in villes:
        h = ville["hourly"]
        series.append(
            pd.Series(h[variable], index=pd.to_datetime(h["time"], utc=True), dtype=float)
        )
    heures = pd.concat(series, axis=1)
    heures = (heures * POIDS).sum(axis=1, skipna=False).dropna().tz_convert(FUSEAU)
    groupes = heures.groupby(heures.index.tz_localize(None).normalize())
    jours = pd.DataFrame({"t_moy": groupes.mean(), "t_min": groupes.min(), "t_max": groupes.max()})
    return jours[groupes.count() >= 23]


def construire(meteo: pd.DataFrame, veille: pd.Series | None = None) -> pd.DataFrame:
    """`veille` : température moyenne de la veille, si elle ne vient pas de `meteo`."""
    x = meteo.copy()
    jours = x.index
    if veille is None:
        veille = x["t_moy"].reindex(jours - pd.Timedelta(days=1))
    x["degres_jours"] = (CONFORT - x["t_moy"]).clip(lower=0)
    x["froid_veille"] = np.clip(CONFORT - np.asarray(veille, dtype=float), 0, None)
    for j in range(6):
        x[f"jour_{j}"] = (jours.dayofweek == j).astype(float)
    x["conge"] = [float(est_conge(j.date())) for j in jours]
    x["tendance"] = (jours - pd.Timestamp("2019-01-01")).days / 365.25
    angle = 2 * np.pi * jours.dayofyear / 365.25
    x["saison_sin"], x["saison_cos"] = np.sin(angle), np.cos(angle)
    return x


def hiver(jours: pd.DatetimeIndex) -> np.ndarray:
    """2021 désigne l'hiver 2021-2022 ; 0 hors de la saison (décembre à mars)."""
    return np.where(jours.month == 12, jours.year, np.where(jours.month <= 3, jours.year - 1, 0))
