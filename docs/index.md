# Pointe d'hiver

**La question :** fera-t-il assez froid pour faire grimper la demande d'électricité au Québec, demain ou après-demain ?

Au Québec, on se chauffe surtout à l'électricité. Lors des grands froids, la demande monte pour tout le monde en même temps. Cet outil estime le sommet de la journée et dit s'il est faible, moyen ou élevé pour un hiver.

[Voir la prévision](/){ .md-button }

!!! warning "Projet indépendant"
    Sans lien avec Hydro-Québec. Seul son avis officiel annonce un événement de pointe.

## En une minute

- **Entrée :** la météo prévue pour trois villes et le calendrier.
- **Sortie :** le sommet de la demande en mégawatts, une marge d'erreur et un niveau.
- **Deux méthodes côte à côte :** une règle simple et un modèle plus complet. Aucune n'est encore prouvée meilleure.
- **Preuve :** un journal public, rempli avant chaque journée.

## Comment les pièces s'emboîtent

```mermaid
flowchart LR
  M[Météo prévue<br>Open-Meteo] --> P[Calcul<br>Python]
  R[Nombres appris<br>modele.json] --> P
  P --> A[API<br>FastAPI]
  A --> W[Page web<br>React]
  P -->|chaque matin| J[Journal public<br>GitHub Actions]
  H[Demande réelle<br>Hydro-Québec] -->|le soir| J
  J --> A
```

Un seul petit serveur sert la page, l'API et cette documentation. L'apprentissage se fait à part : le serveur ne lit que quelques nombres, ce qui le garde léger.
