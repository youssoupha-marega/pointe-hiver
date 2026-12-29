import csv
import json
from datetime import date

import httpx
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from pointe import api, journal
from pointe.previsions import calculer, modele, niveau, prevoir
from pointe.variables import SIMPLES, TOUTES, construire, est_conge, hiver, meteo_par_jour

MATIN = pd.Timestamp("2027-01-11 06:00", tz="America/Toronto")


def villes(temperature: float, debut="2027-01-09", jours=7) -> list[dict]:
    heures = pd.date_range(debut, periods=jours * 24, freq="h")
    ville = {"hourly": {"time": [f"{h:%Y-%m-%dT%H:%M}" for h in heures]}}
    ville["hourly"]["temperature_2m"] = [temperature] * len(heures)
    return [ville] * 3


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        api, "chercher_meteo", lambda: villes(-20, f"{pd.Timestamp.now():%Y-%m-%d}")
    )
    monkeypatch.setattr(api, "previsions_memoire", api.Memoire(60, api.calculer_previsions))
    monkeypatch.setattr(api, "journal_memoire", api.Memoire(60, api.lire_journal))
    with TestClient(api.app) as c:
        yield c


def test_conges_et_saison():
    assert est_conge(date(2026, 12, 25)) and est_conge(date(2027, 1, 2))
    assert est_conge(date(2025, 4, 18)) and est_conge(date(2025, 4, 21))  # Pâques 2025 : 20 avril
    assert not est_conge(date(2027, 1, 12))
    jours = pd.DatetimeIndex(["2024-12-01", "2025-03-31", "2025-04-01", "2025-11-30"])
    assert hiver(jours).tolist() == [2024, 2024, 0, 0]


def test_une_journee_suit_l_heure_de_montreal():
    # 24 h UTC ne couvrent aucune journée entière de Montréal : rien n'est inventé.
    assert meteo_par_jour(villes(-10, jours=1)).empty
    assert len(meteo_par_jour(villes(-10, jours=3))) == 2


def test_une_ville_manquante_n_est_pas_ignoree():
    trois = villes(-10)
    trous = {"hourly": trois[0]["hourly"] | {"temperature_2m": [None] * 168}}
    assert meteo_par_jour([trois[0], trous, trois[2]]).empty


def test_le_froid_augmente_la_prevision():
    m = modele()
    for methode in m["methodes"]:
        valeurs = [prevoir(villes(t), MATIN)[0] for t in (-25, -10, 5)]
        role = "principale" if methode == m["principale"] else "comparee"
        mw = [v[role]["max_mw"] for v in valeurs]
        assert mw == sorted(mw, reverse=True)
        assert valeurs[0][role]["bas_mw"] < mw[0] < valeurs[0][role]["haut_mw"]


def test_le_calcul_suit_les_nombres_enregistres():
    m = modele()
    assert set(m["methodes"][m["principale"]]["poids"]) == set(SIMPLES)
    assert set(m["methodes"][m["comparee"]]["poids"]) == set(TOUTES)
    x = construire(meteo_par_jour(villes(-20))).loc[pd.Timestamp("2027-01-12")]
    poids = m["methodes"][m["principale"]]
    attendu = poids["constante"] + 36 * poids["poids"]["degres_jours"] + poids["poids"]["jour_1"]
    assert calculer(x, m["principale"]) == pytest.approx(attendu)


def test_niveaux():
    m = modele()
    assert niveau(m["seuil_moyen"]) == "faible"
    assert niveau(m["seuil_moyen"] + 1) == "moyen"
    assert niveau(m["seuil_eleve"] + 1) == "élevé"


def test_meteo_incomplete_refusee():
    with pytest.raises(ValueError, match="incomplète"):
        prevoir(villes(-10, jours=3), MATIN)


def test_api_previsions(client):
    corps = client.get("/api/previsions").json()
    assert [j["horizon"] for j in corps["jours"]] == [1, 2]
    assert corps["jours"][0]["principale"]["methode"] == modele()["principale"]


def test_api_dit_quand_la_meteo_manque(client, monkeypatch):
    def panne():
        raise httpx.ConnectError("panne")

    monkeypatch.setattr(api, "previsions_memoire", api.Memoire(60, panne))
    reponse = client.get("/api/previsions")
    assert reponse.status_code == 503
    assert "indisponible" in reponse.json()["detail"]


def test_api_simulation(client):
    semaine = client.get("/api/simuler?temperature=-20").json()
    repos = client.get("/api/simuler?temperature=-20&fin_de_semaine=true").json()
    assert semaine["max_mw"] > repos["max_mw"]
    assert client.get("/api/simuler?temperature=-80").status_code == 422


def test_les_resultats_publies_correspondent_aux_previsions(client):
    """Recompte les jours élevés à partir des lignes publiées."""
    evaluation = client.get("/api/evaluation").json()
    passe = [j for h in range(2021, 2025) for j in client.get(f"/api/historique?hiver={h}").json()]
    ligne = next(
        x
        for x in evaluation["evaluation"]["tableau"]
        if (x["methode"], x["horizon"], x["hiver"]) == (evaluation["principale"], 1, "tous")
    )
    eleves = [j for j in passe if j["reel_mw"] > j["seuil_eleve"]]
    assert len(passe) == ligne["jours"]
    assert len(eleves) == ligne["jours_eleves"]
    assert sum(j["principale_mw"] > j["seuil_eleve"] for j in eleves) == ligne["vus"]
    ecart = np.mean([abs(j["principale_mw"] - j["reel_mw"]) for j in passe])
    assert ecart == pytest.approx(ligne["erreur_mw"], abs=1)


def test_journal_n_ecrit_pas_deux_fois(tmp_path, monkeypatch):
    monkeypatch.setattr(journal, "PREVISIONS", tmp_path / "previsions.csv")
    monkeypatch.setattr(journal, "chercher_meteo", lambda: villes(-15))
    assert journal.noter_previsions(MATIN) == 4
    contenu = journal.PREVISIONS.read_text(encoding="utf-8")
    monkeypatch.setattr(journal, "chercher_meteo", lambda: villes(-30))
    assert journal.noter_previsions(MATIN) == 0
    assert journal.PREVISIONS.read_text(encoding="utf-8") == contenu


def test_maximum_seulement_pour_une_journee_complete():
    quarts = pd.date_range("2027-01-11 05:00", periods=30 * 4, freq="15min", tz="UTC")
    lignes = ["date,valeurs_demandetotal"]
    lignes += [f"{q.isoformat()},{30000 + (q.hour == 13) * 4000}" for q in quarts]
    assert journal.maximums("\ufeff" + "\n".join(lignes)) == {"2027-01-11": 34000}


def test_journal_publie(client):
    with journal.PREVISIONS.open(encoding="utf-8", newline="") as f:
        attendu = len(list(csv.DictReader(f)))
    assert len(client.get("/api/journal").json()) == attendu
    assert json.loads(client.get("/api/openapi.json").text)["info"]["title"] == "Pointe d'hiver"
