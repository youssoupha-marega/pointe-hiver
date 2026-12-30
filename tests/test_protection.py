"""La protection arrête les abus sans gêner les autres visiteurs."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from pointe.api import app
from pointe.protection import proteger


def petite_app() -> TestClient:
    a = FastAPI()
    proteger(a, maximum=2)
    a.get("/api/essai")(lambda: "ok")
    return TestClient(a)


def codes(client: TestClient, n: int, **entetes) -> list[int]:
    h = {k.replace("_", "-"): v for k, v in entetes.items()}
    return [client.get("/api/essai", headers=h).status_code for _ in range(n)]


def test_un_abus_est_arrete_sans_bloquer_les_autres():
    c = petite_app()
    assert codes(c, 3, x_forwarded_for="192.0.2.1") == [200, 200, 429]
    assert codes(c, 1, x_forwarded_for="192.0.2.2") == [200]


def test_une_fausse_adresse_ne_contourne_pas_la_limite():
    c = petite_app()
    r = [
        codes(c, 1, x_forwarded_for=f"198.51.100.{i}, 192.0.2.1", cf_connecting_ip=f"203.0.113.{i}")
        for i in range(3)
    ]
    assert r == [[200], [200], [429]]


def test_derriere_cloudflare_chaque_visiteur_est_compte_a_part():
    c = petite_app()
    r = [
        codes(c, 1, x_forwarded_for="173.245.48.9", cf_connecting_ip=f"203.0.113.{i}")
        for i in range(3)
    ]
    assert r == [[200]] * 3


def test_robots_txt():
    r = TestClient(app).get("/robots.txt")
    assert r.status_code == 200 and "Disallow: /api/" in r.text
