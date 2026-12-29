# Relancer chez soi

Il faut Python 3.12 et Node 22.

```bash
git clone https://github.com/youssoupha-marega/pointe-hiver
cd pointe-hiver
pip install -r requirements-dev.txt

# L'interface et la documentation
npm --prefix interface ci && npm --prefix interface run build
mkdocs build

# Le site, sur http://localhost:8000
uvicorn pointe.api:app
```

## Refaire les calculs

```bash
python -m pointe.telecharger   # données brutes, environ 10 Mo
python -m pointe.evaluer       # le test des quatre hivers
python -m pointe.produire      # les nombres lus par l'API
git diff resultats             # aucune différence attendue
```

Une petite différence est possible si Hydro-Québec ou Open-Meteo corrige ses archives.

## Vérifier le code

```bash
pytest
npm --prefix interface test
```
