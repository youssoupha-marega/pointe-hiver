# Pointe d'hiver

**Fera-t-il assez froid pour faire grimper la demande d'électricité au Québec ?** Le site donne une prévision pour demain et après-demain, puis montre ses erreurs.

**[Voir le site](https://pointe-hiver-a11dbf5c676f.herokuapp.com/)** · [Documentation](https://pointe-hiver-a11dbf5c676f.herokuapp.com/guide/) · [Essayer l'API](https://pointe-hiver-a11dbf5c676f.herokuapp.com/api/docs)

[![Page d'accueil : la prévision pour demain et après-demain](docs/images/accueil.png)](https://pointe-hiver-a11dbf5c676f.herokuapp.com/)

La première ouverture peut prendre quelques secondes : le petit serveur se réveille.

> Projet indépendant, sans lien avec Hydro-Québec. Seul son avis officiel compte.

## Le problème et la solution

- **Le problème :** Quand il fait très froid, la demande d'électricité grimpe dans tout le Québec. Le savoir la veille aide à choisir quand lancer ses gros appareils.
- **La solution :** Le site annonce le niveau prévu pour demain et après-demain, puis montre ses erreurs.
- **Le résultat :** Sur quatre hivers, le modèle complet a repéré 50 des 72 jours de forte demande, avec 20 fausses alertes.

## Ce qu'on peut vérifier

- **Un [journal public](journal/previsions.csv).** Chaque matin d'hiver, la prévision est écrite avant la journée. La vraie demande est ajoutée après.
- **Un test sur quatre hivers**, avec la météo annoncée à l'époque et non celle observée.
- **Les échecs.** En décembre 2025, la règle simple a manqué les 7 jours les plus chargés. Le modèle complet en a vu 3.
- **Des résultats refaisables.** Trois commandes retéléchargent les données et refont les calculs.

| Pour le lendemain, 461 jours | Erreur moyenne | Jours élevés vus | Annoncés à tort |
|---|---|---|---|
| Règle simple | 1 228 MW | 36 sur 72 | 8 |
| Modèle complet | 1 078 MW | 50 sur 72 | 20 |

Le modèle complet n'a gagné que deux hivers sur quatre : pas assez pour remplacer la règle, selon le [protocole](docs/protocole.md). Les deux sont donc suivis en public cet hiver.

## Comment c'est fait

- **Calcul :** Python, pandas et scikit-learn.
- **API :** FastAPI, avec sa page d'essai.
- **Interface :** React et TypeScript, courbe dessinée sans bibliothèque.
- **Documentation :** MkDocs, servie avec le site.
- **Automatisation :** GitHub Actions pour les tests, la mise en ligne et le journal.

Pour l'installer, suivez [Relancer chez soi](docs/relancer.md).

## Données et licences

Demande : [Hydro-Québec](https://donnees.hydroquebec.com), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.fr), usage non commercial. Météo : [Open-Meteo](https://open-meteo.com), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Les fichiers de `resultats/` et `journal/` en sont tirés et suivent ces licences. Seul le code est sous licence [MIT](LICENSE).

Réalisé par [Youssoupha Marega](https://www.youssouphamarega.com).
