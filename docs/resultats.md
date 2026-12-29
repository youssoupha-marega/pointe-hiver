# Les résultats

Tous les chiffres portent sur la prévision pour le lendemain, avec la météo annoncée à l'époque.

## Quatre hivers, 461 jours

| Méthode | Erreur moyenne | Jours élevés vus | Annoncés à tort |
|---|---|---|---|
| Froid seul | 1 402 MW | 30 sur 72 | 5 |
| **Règle simple** | 1 228 MW | 36 sur 72 | 8 |
| **Modèle complet** | 1 078 MW | 50 sur 72 | 20 |
| Arbres de décision | 1 206 MW | 41 sur 72 | 16 |

Le modèle complet réduit l'erreur de 12 %, avec un intervalle de 2 % à 21 %. Il voit plus de jours élevés, mais se trompe aussi plus souvent en les annonçant.

## Hiver par hiver

| Méthode | 2021-2022 | 2022-2023 | 2023-2024 | 2024-2025 |
|---|---|---|---|---|
| Règle simple | 1 459 | **1 030** | **1 004** | 1 374 |
| Modèle complet | **1 119** | 1 230 | 1 046 | **912** |

Le modèle complet ne gagne que deux hivers sur quatre. Le protocole en demandait trois : il n'a pas remplacé la règle simple.

## Décembre 2025, le contrôle final

| Méthode | Erreur moyenne | Jours élevés vus |
|---|---|---|
| Règle simple | 2 135 MW | 0 sur 7 |
| Modèle complet | 1 264 MW | 3 sur 7 |

**C'est un échec, surtout pour la règle simple.** Elle a prévu trop bas tous les jours. Une cause probable : elle ne tient pas compte de la croissance de la demande d'une année à l'autre.

On aurait pu changer de méthode après avoir vu ce mois. On ne l'a pas fait : choisir après coup fausse la comparaison. Les deux méthodes sont suivies cet hiver dans le [journal public](https://github.com/youssoupha-marega/pointe-hiver/tree/main/journal), et c'est lui qui tranchera.

## Les limites

- Un seul nombre pour tout le Québec : rien sur un quartier ou un logement.
- Une journée très froide reste rare : 72 jours élevés, c'est peu pour juger.
- Une forte demande n'est pas un événement de pointe officiel.
- Le vent, l'humidité et l'ensoleillement ne sont pas utilisés.
