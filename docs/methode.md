# La méthode

## Mesurer le froid

Les **degrés-jours** comptent les degrés sous 16 °C, en moyenne sur la journée. À −10 °C, cela fait 26. Plus le nombre est grand, plus on chauffe.

## Les deux méthodes affichées

| | Règle simple | Modèle complet |
|---|---|---|
| Froid de la journée | oui | oui |
| Jour de la semaine, congés | oui | oui |
| Minimum et maximum de la journée | | oui |
| Froid de la veille | | oui |
| Croissance d'une année à l'autre | | oui |
| Moment de l'hiver | | oui |
| Calcul | régression linéaire | régression Ridge |

Selon la règle simple, un degré de moins ajoute environ 500 MW au sommet.

## Les niveaux

Ils comparent la prévision aux sommets quotidiens des hivers depuis 2019.

- **Élevé :** au-dessus de 35 314 MW, dépassé un jour d'hiver sur dix.
- **Moyen :** au-dessus de 32 540 MW, dépassé trois jours sur dix.
- **Faible :** en dessous.

Si les deux méthodes donnent des niveaux différents, la page affiche « Avis partagés ».

## La marge d'erreur

Elle vient des erreurs des quatre hivers testés. Elle visait 80 % des jours. Vérifiée sur des hivers non utilisés pour la calculer, elle en couvre moins :

| | Demain | Après-demain |
|---|---|---|
| Règle simple | 74 % | 75 % |
| Modèle complet | 72 % | 66 % |
