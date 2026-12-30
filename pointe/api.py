"""API et page web de Pointe d'hiver."""

import csv
import io
import json
import logging
import os
import time
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from threading import Lock
from typing import Annotated, Literal

import httpx
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from pointe import journal
from pointe.previsions import RESULTATS, chercher_meteo, modele, prevoir, simuler
from pointe.protection import proteger
from pointe.variables import FUSEAU

RACINE = Path(__file__).parent.parent
JOURNAL_EN_LIGNE = os.getenv("JOURNAL_URL", "")
Niveau = Literal["faible", "moyen", "élevé"]


class Estimation(BaseModel):
    methode: str
    max_mw: int = Field(description="Demande maximale prévue, en mégawatts")
    bas_mw: int = Field(description="Bas de la fourchette visant 80 % des jours")
    haut_mw: int = Field(description="Haut de la fourchette visant 80 % des jours")
    niveau: Niveau


class Prevision(BaseModel):
    date: date
    jour: str
    horizon: int = Field(description="1 pour demain, 2 pour après-demain")
    en_saison: bool = Field(description="Vrai du 1er décembre au 31 mars")
    temperature: float
    raison: str
    principale: Estimation
    comparee: Estimation


class Previsions(BaseModel):
    calculees_a: str
    seuil_moyen: int
    seuil_eleve: int
    jours: list[Prevision]


class Simulation(Estimation):
    raison: str


class JourPasse(BaseModel):
    date: date
    temperature: float
    reel_mw: int
    niveau_reel: Niveau
    principale_mw: int
    comparee_mw: int
    seuil_moyen: int
    seuil_eleve: int


class LigneJournal(BaseModel):
    emise_le: str
    date: date
    horizon: int
    temperature: float
    methode: str
    max_mw: int
    bas_mw: int
    haut_mw: int
    niveau: Niveau
    reel_mw: int | None = Field(description="Vide tant que la journée n'est pas terminée")


class Sante(BaseModel):
    statut: str
    modele_appris_au: date
    journal_jusqu_au: str | None = Field(description="Dernière prévision écrite au journal")


class Memoire:
    """Garde un résultat pendant une durée fixée, pour ménager les sources extérieures."""

    def __init__(self, duree: int, calcul):
        self.duree, self.calcul, self.verrou = duree, calcul, Lock()
        self.valeur, self.expire = None, 0.0

    def lire(self):
        with self.verrou:
            if time.monotonic() > self.expire:
                self.valeur = self.calcul()
                self.expire = time.monotonic() + self.duree
            return self.valeur


def calculer_previsions() -> dict:
    maintenant = pd.Timestamp.now(tz=FUSEAU)
    m = modele()
    return {
        "calculees_a": maintenant.isoformat(timespec="minutes"),
        "seuil_moyen": m["seuil_moyen"],
        "seuil_eleve": m["seuil_eleve"],
        "jours": prevoir(chercher_meteo(), maintenant),
    }


def lire_journal() -> list[dict]:
    """Lit le journal publié sur GitHub ; à défaut, la copie livrée avec l'application."""
    previsions, reel = journal.lire(journal.PREVISIONS), journal.lire(journal.REEL)
    if JOURNAL_EN_LIGNE:
        try:
            textes = [
                httpx.get(f"{JOURNAL_EN_LIGNE}/{nom}.csv", timeout=10).raise_for_status().text
                for nom in ("previsions", "reel")
            ]
            previsions, reel = (list(csv.DictReader(io.StringIO(t))) for t in textes)
        except httpx.HTTPError as erreur:
            logging.warning("Journal en ligne indisponible : %s", erreur)
    connus = {ligne["date"]: ligne["max_mw"] for ligne in reel}
    return [ligne | {"reel_mw": connus.get(ligne["date"])} for ligne in reversed(previsions)]


previsions_memoire = Memoire(1800, calculer_previsions)
journal_memoire = Memoire(900, lire_journal)


@asynccontextmanager
async def demarrer(app: FastAPI):
    app.state.passe = pd.read_csv(RESULTATS / "previsions.csv", parse_dates=["date"])
    app.state.evaluation = {
        nom: json.loads((RESULTATS / f"{nom}.json").read_text(encoding="utf-8"))
        for nom in ("evaluation", "controle_final")
    }
    yield


app = FastAPI(
    title="Pointe d'hiver",
    version="1.0.0",
    description=(
        "Prévision de la demande maximale d'électricité au Québec, pour demain et après-demain.\n\n"
        "**Projet indépendant, sans lien avec Hydro-Québec.** "
        "Données d'Hydro-Québec sous licence CC BY-NC 4.0, météo d'Open-Meteo sous CC BY 4.0."
    ),
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
    lifespan=demarrer,
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
proteger(app)


@app.get("/api/previsions", tags=["En direct"], summary="Demain et après-demain")
def previsions() -> Previsions:
    try:
        return previsions_memoire.lire()
    except (httpx.HTTPError, ValueError, KeyError) as erreur:
        logging.warning("Prévision impossible : %s", erreur)
        raise HTTPException(
            503, "Prévision indisponible : la météo n'a pas pu être lue."
        ) from erreur


@app.get("/api/simuler", tags=["En direct"], summary="Et s'il faisait −20 °C un mardi ?")
def simulation(
    temperature: Annotated[float, Query(ge=-35, le=15, description="Moyenne de la journée, en °C")],
    fin_de_semaine: bool = False,
) -> Simulation:
    aujourdhui = pd.Timestamp.now(tz=FUSEAU).tz_localize(None).normalize()
    annee = aujourdhui.year if aujourdhui.month == 12 else aujourdhui.year - 1
    milieu_janvier = pd.Timestamp(annee + 1, 1, 15)
    voulu = 5 if fin_de_semaine else 1
    ecart = (voulu - milieu_janvier.dayofweek) % 7
    return simuler(temperature, milieu_janvier + pd.Timedelta(days=ecart))


@app.get("/api/journal", tags=["Preuves"], summary="Prévisions écrites avant la journée")
def lire() -> list[LigneJournal]:
    return journal_memoire.lire()


@app.get("/api/historique", tags=["Preuves"], summary="Test sur les hivers passés")
def historique(
    hiver: Annotated[
        int, Query(ge=2021, le=2025, description="2024 pour l'hiver 2024-2025")
    ] = 2024,
) -> list[JourPasse]:
    m, passe = modele(), app.state.passe
    choisis = passe[(passe["hiver"] == hiver) & (passe["horizon"] == 1)]

    def reel(r) -> Niveau:
        if r["reel"] > r["seuil_eleve"]:
            return "élevé"
        return "moyen" if r["reel"] > r["seuil_moyen"] else "faible"

    return [
        JourPasse(
            date=r["date"].date(),
            temperature=r["temperature"],
            reel_mw=round(r["reel"]),
            niveau_reel=reel(r),
            principale_mw=round(r[m["principale"]]),
            comparee_mw=round(r[m["comparee"]]),
            seuil_moyen=round(r["seuil_moyen"]),
            seuil_eleve=round(r["seuil_eleve"]),
        )
        for _, r in choisis.iterrows()
    ]


@app.get("/api/evaluation", tags=["Preuves"], summary="Résultats du test, échecs compris")
def evaluation() -> dict:
    m = modele()
    return app.state.evaluation | {
        "principale": m["principale"],
        "comparee": m["comparee"],
        "couverture": {nom: v["couverture"] for nom, v in m["methodes"].items()},
    }


@app.get("/api/sante", tags=["Service"], summary="État du service")
def sante() -> Sante:
    lignes = journal_memoire.lire()
    dernier = max((ligne["emise_le"] for ligne in lignes), default=None)
    return Sante(statut="ok", modele_appris_au=modele()["appris_au"], journal_jusqu_au=dernier)


for chemin, dossier in (("/guide", RACINE / "site"), ("/", RACINE / "interface" / "dist")):
    if dossier.exists():
        app.mount(chemin, StaticFiles(directory=dossier, html=True), name=dossier.name)
