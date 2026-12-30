"""Protection contre les abus : robots.txt et limite de demandes par visiteur."""

import time
from collections import Counter
from ipaddress import ip_address, ip_network

from fastapi import FastAPI
from fastapi.responses import JSONResponse, PlainTextResponse
from starlette.datastructures import Headers

# Adresses publiées par Cloudflare : https://www.cloudflare.com/ips/
CLOUDFLARE = [
    ip_network(r)
    for r in (
        "173.245.48.0/20",
        "103.21.244.0/22",
        "103.22.200.0/22",
        "103.31.4.0/22",
        "141.101.64.0/18",
        "108.162.192.0/18",
        "190.93.240.0/20",
        "188.114.96.0/20",
        "197.234.240.0/22",
        "198.41.128.0/17",
        "162.158.0.0/15",
        "104.16.0.0/13",
        "104.24.0.0/14",
        "172.64.0.0/13",
        "131.0.72.0/22",
        "2400:cb00::/32",
        "2606:4700::/32",
        "2803:f800::/32",
        "2405:b500::/32",
        "2405:8100::/32",
        "2a06:98c0::/29",
        "2c0f:f248::/32",
    )
]

ROBOTS = """User-agent: *
Disallow: /api/

User-agent: AhrefsBot
User-agent: Amazonbot
User-agent: Bytespider
User-agent: CCBot
User-agent: DotBot
User-agent: GPTBot
User-agent: MJ12bot
User-agent: PetalBot
User-agent: SemrushBot
User-agent: meta-externalagent
Disallow: /
"""


def visiteur(entetes: Headers, defaut: str = "") -> str:
    """Heroku ajoute la vraie adresse à la fin. L'en-tête de Cloudflare compte si elle est à lui."""
    adresse = entetes.get("x-forwarded-for", "").split(",")[-1].strip() or defaut
    try:
        ip = ip_address(adresse)
    except ValueError:
        return adresse
    if any(ip in r for r in CLOUDFLARE):
        return entetes.get("cf-connecting-ip", adresse)
    return adresse


class Limite:
    """Compte les demandes à l'API, en mémoire, puis oublie tout à la fin de la période."""

    def __init__(self, app, maximum: int, duree: int = 60):
        self.app, self.maximum, self.duree = app, maximum, duree
        self.fin, self.compte = 0.0, Counter()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"].startswith("/api/"):
            if time.monotonic() > self.fin:
                self.fin, self.compte = time.monotonic() + self.duree, Counter()
            qui = visiteur(Headers(scope=scope), (scope.get("client") or ("",))[0])
            self.compte[qui] += 1
            if self.compte[qui] > self.maximum:
                refus = JSONResponse(
                    {"detail": "Trop de demandes. Attendez une minute, puis réessayez."},
                    status_code=429,
                    headers={"Retry-After": str(self.duree)},
                )
                return await refus(scope, receive, send)
        await self.app(scope, receive, send)


def proteger(app: FastAPI, maximum: int = 240) -> None:
    app.add_middleware(Limite, maximum=maximum)

    @app.get("/robots.txt", include_in_schema=False)
    def robots() -> PlainTextResponse:
        return PlainTextResponse(ROBOTS)
