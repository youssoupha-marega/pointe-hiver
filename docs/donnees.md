# Les données

| Source | Contenu | Usage | Licence |
|---|---|---|---|
| [Hydro-Québec, historique de la demande](https://donnees.hydroquebec.com/explore/dataset/historique-demande-electricite-quebec/) | Demande moyenne par heure, 2019 à 2025 | Apprendre et tester | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.fr) |
| [Hydro-Québec, demande récente](https://donnees.hydroquebec.com/explore/dataset/demande-electricite-quebec/) | Demande aux 15 minutes, environ deux jours | Remplir le journal | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.fr) |
| [Open-Meteo, météo observée](https://open-meteo.com/en/docs/historical-weather-api) | Température par heure | Apprendre | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr) |
| [Open-Meteo, anciennes prévisions](https://open-meteo.com/en/docs/previous-runs-api) | Ce que la météo annonçait 2 et 3 jours avant | Tester honnêtement | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr) |
| [Open-Meteo, prévision](https://open-meteo.com/en/docs) | Les prochains jours | Prévision en direct | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr) |

Les données d'Hydro-Québec sont réservées à un usage **non commercial**. Elles ont été transformées : résumées en un maximum par jour.

## Ce qu'on en fait

- Les heures sont ramenées à l'heure de Montréal. Une journée est gardée si au moins 23 heures sont connues.
- La température est une moyenne de Montréal (75 %), Québec (18 %) et Sherbrooke (7 %). Ces poids sont approximatifs.
- Si une ville manque, la journée est refusée. Rien n'est inventé.

## Un piège évité

Tester avec la météo **observée** donnerait de trop beaux résultats : le matin, on ne connaît pas la météo du lendemain. Le test utilise donc les prévisions de l'époque. Pour le lendemain, elles se trompaient de 1,3 °C en moyenne.
