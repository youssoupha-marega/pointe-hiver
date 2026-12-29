"""Tient le journal public : python -m pointe.journal

Lancé chaque matin par GitHub Actions. La prévision est enregistrée avant la journée ;
la demande réelle est ajoutée après. Une prévision déjà écrite n'est jamais modifiée.
"""

import csv
import io
from pathlib import Path

import httpx
import pandas as pd

from pointe.previsions import chercher_meteo, modele, prevoir
from pointe.variables import FUSEAU

DOSSIER = Path(__file__).parent.parent / "journal"
PREVISIONS, REEL = DOSSIER / "previsions.csv", DOSSIER / "reel.csv"
DEMANDE = (
    "https://donnees.hydroquebec.com/api/explore/v2.1/catalog/datasets/"
    "demande-electricite-quebec/exports/csv?delimiter=%2C"
)
CHAMPS = [
    "emise_le",
    "date",
    "horizon",
    "temperature",
    "methode",
    "max_mw",
    "bas_mw",
    "haut_mw",
    "niveau",
]


def lire(fichier: Path) -> list[dict]:
    if not fichier.exists():
        return []
    with fichier.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ajouter(fichier: Path, champs: list[str], lignes: list[dict]) -> None:
    nouveau = not fichier.exists()
    with fichier.open("a", encoding="utf-8", newline="") as f:
        redacteur = csv.DictWriter(f, champs, lineterminator="\n")
        if nouveau:
            redacteur.writeheader()
        redacteur.writerows(lignes)


def maximums(texte: str) -> dict[str, int]:
    """Maximum des moyennes horaires, pour chaque journée complète du flux au quart d'heure."""
    d = pd.read_csv(io.StringIO(texte.lstrip("\ufeff"))).dropna()
    quarts = pd.Series(
        d["valeurs_demandetotal"].to_numpy(), index=pd.to_datetime(d["date"], utc=True)
    ).sort_index()
    groupes = quarts.groupby(quarts.index.floor("h"))
    heures = groupes.mean()[groupes.count() == 4].tz_convert(FUSEAU)
    jours = heures.groupby(heures.index.tz_localize(None).normalize())
    return {f"{j:%Y-%m-%d}": round(v) for j, v in jours.max()[jours.count() >= 23].items()}


def noter_previsions(maintenant: pd.Timestamp) -> int:
    deja = {(ligne["date"], ligne["horizon"]) for ligne in lire(PREVISIONS)}
    lignes = []
    for p in prevoir(chercher_meteo(), maintenant):
        if not p["en_saison"] or (p["date"], str(p["horizon"])) in deja:
            continue
        commun = {"emise_le": f"{maintenant.tz_convert('UTC'):%Y-%m-%dT%H:%MZ}"}
        commun |= {c: p[c] for c in ("date", "horizon", "temperature")}
        lignes += [commun | p[role] for role in ("principale", "comparee")]
    if lignes:
        ajouter(PREVISIONS, CHAMPS, lignes)
    return len(lignes)


def noter_reel() -> int:
    reponse = httpx.get(DEMANDE, timeout=30, follow_redirects=True)
    reponse.raise_for_status()
    deja = {ligne["date"] for ligne in lire(REEL)}
    nouveaux = [
        {"date": j, "max_mw": v} for j, v in maximums(reponse.text).items() if j not in deja
    ]
    if nouveaux:
        ajouter(REEL, ["date", "max_mw"], nouveaux)
    return len(nouveaux)


if __name__ == "__main__":
    DOSSIER.mkdir(exist_ok=True)
    modele()
    print(noter_previsions(pd.Timestamp.now(tz=FUSEAU)), "prévisions ajoutées")
    print(noter_reel(), "journées réelles ajoutées")
