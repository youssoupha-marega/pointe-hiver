# Protocole de test

Écrit **avant** de lire les résultats. Un premier essai, lancé plus tôt, a été arrêté sans être lu. Les dates du dépôt ne suffisent pas à le prouver : la vraie preuve sera le journal public de cet hiver.

## Ce qu'on prévoit

La demande maximale d'électricité de la journée au Québec (moyenne horaire, en MW), du 1er décembre au 31 mars, heure de Montréal.

La prévision est faite à 6 h, pour demain et après-demain.

- **Élevé** : au-dessus du 90e centile des maximums quotidiens des hivers précédents.
- **Moyen** : entre le 70e et le 90e centile.
- **Faible** : en dessous.

## Ce qu'on utilise

Température prévue, calendrier et tendance d'une année à l'autre. Pas de demande de la veille : l'historique public est publié avec des mois de retard.

Pour demain, on prend la prévision météo faite deux jours avant chaque heure ; pour après-demain, trois jours avant. Celle faite la veille serait parfois publiée après 6 h, donc trop tard.

Avant 2022, ces prévisions ne sont pas archivées. L'apprentissage utilise alors la météo observée.

## Ce qu'on compare

1. Froid seul : une droite sur les degrés-jours.
2. **Règle de référence** : degrés-jours et jour de la semaine.
3. Ridge avec toutes les variables.
4. Arbres boostés avec toutes les variables.

## Comment on teste

Quatre hivers, de 2021-2022 à 2024-2025. Pour chacun, les modèles n'apprennent que sur les hivers précédents. Décembre 2025 est gardé pour un contrôle final, ouvert une seule fois.

## La décision

On garde la règle de référence, sauf si un modèle, pour demain :

- réduit l'erreur moyenne d'au moins 5 % ;
- avec un intervalle à 95 % qui exclut zéro (tirage par blocs d'une semaine) ;
- gagne au moins trois hivers sur quatre ;
- ne manque pas plus de jours élevés.

## Suite, ajoutée après le test des quatre hivers

Résultat : le Ridge réduit l'erreur de 12 %, mais ne gagne que deux hivers sur quatre. Il ne remplit pas le critère. **La règle de référence reste la méthode officielle.**

## Contrôle final et hiver 2026-2027

Contrôle final, ouvert une fois (décembre 2025) : la règle a sous-estimé la demande de 2 135 MW en moyenne et n'a vu aucun des 7 jours élevés ; le Ridge en a vu 3, avec une erreur de 1 264 MW. Ce mois ne change pas la décision : la règle reste officielle, sans être présentée comme fiable. Cet hiver, les deux prévisions sont publiées côte à côte.

Du 31 décembre 2026 au 31 mars 2027, les coefficients et les seuils sont figés. Seules comptent les prévisions pour demain émises avant midi. Le Ridge remplace la règle s'il réduit l'erreur d'au moins 5 %, avec un intervalle à 95 % qui exclut zéro, sans manquer plus de jours élevés. Sinon, ou s'il y a moins de 5 jours élevés, le test continue l'hiver suivant.
