# Utiliser l'API

Tout s'essaie dans le navigateur : [ouvrir l'API interactive](/api/docs).

| Adresse | Réponse |
|---|---|
| `GET /api/previsions` | Demain et après-demain, par les deux méthodes |
| `GET /api/simuler?temperature=-20` | Une journée imaginaire de janvier, par la règle simple |
| `GET /api/journal` | Les prévisions écrites avant la journée et la vraie demande |
| `GET /api/historique?hiver=2024` | Le test jour par jour, de 2021 à 2025 |
| `GET /api/evaluation` | Tous les résultats, échecs compris |
| `GET /api/sante` | L'état du service |

Remplacez `localhost:8000` par l'adresse du site.

```python
import httpx

jours = httpx.get("http://localhost:8000/api/previsions").json()["jours"]
for j in jours:
    print(j["date"], j["principale"]["niveau"], j["principale"]["max_mw"], "MW")
```

Si la météo ne répond pas, `/api/previsions` renvoie le code 503 et « Prévision indisponible ». La réponse est gardée 30 minutes pour ménager la source.
