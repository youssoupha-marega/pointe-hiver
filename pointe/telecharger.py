"""Télécharge les données brutes : python -m pointe.telecharger [dossier]"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

from pointe.variables import VILLES

DEMANDE = (
    "https://donnees.hydroquebec.com/api/explore/v2.1/catalog/datasets/"
    "historique-demande-electricite-quebec/exports/csv?delimiter=%2C"
)
OBSERVEE = "https://archive-api.open-meteo.com/v1/archive"
PREVUE = "https://previous-runs-api.open-meteo.com/v1/forecast"
LIEUX = {
    "latitude": ",".join(str(la) for la, _ in VILLES.values()),
    "longitude": ",".join(str(lo) for _, lo in VILLES.values()),
    "timezone": "GMT",
}


def fichiers() -> dict[str, tuple[str, dict | None]]:
    observee = {"start_date": "2018-12-25", "end_date": "2026-01-02", "hourly": "temperature_2m"}
    liste = {"demande.csv": (DEMANDE, None), "meteo.json": (OBSERVEE, LIEUX | observee)}
    for annee in range(2021, 2026):
        prevue = {
            "start_date": f"{annee}-11-25",
            "end_date": f"{annee + 1}-04-02" if annee < 2025 else "2026-01-02",
            "hourly": "temperature_2m_previous_day2,temperature_2m_previous_day3",
        }
        liste[f"prev_{annee}.json"] = (PREVUE, LIEUX | prevue)
    return liste


def telecharger(dossier: Path) -> None:
    dossier.mkdir(parents=True, exist_ok=True)

    def un(element):
        nom, (adresse, parametres) = element
        reponse = httpx.get(adresse, params=parametres, timeout=120, follow_redirects=True)
        reponse.raise_for_status()
        (dossier / nom).write_bytes(reponse.content)
        print(nom, f"{len(reponse.content) / 1e6:.1f} Mo")

    with ThreadPoolExecutor(3) as groupe:
        list(groupe.map(un, fichiers().items()))


if __name__ == "__main__":
    telecharger(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("donnees/brut"))
