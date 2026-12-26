# DashboardAero26

Dashboard web d'analyse de vols aéronautiques, réalisé avec Python, Streamlit, Pandas et Plotly.

## Description

- Accès protégé par une page de connexion
- Filtres : période, compagnies, types d'avion, aéroports de départ
- 6 indicateurs clés (KPI)
- Onglets : vue d'ensemble, routes et compagnies, flotte, carburant et CO₂, carte des flux, données
- Export CSV des vols filtrés

Données : `flights_aero.csv` (600 vols, 6 compagnies, 6 types d'avions, 8 aéroports, du 01/01/2025 au 07/09/2025).

## Installation (Windows, Python 3.12)

Ouvrir un terminal dans le dossier du projet, puis :

```
py -3.12 -m pip install -r requirements.txt
```

## Lancement

```
py -3.12 -m streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501

## Déploiement sur Streamlit Community Cloud

1. Envoyer les 4 fichiers à la racine d'un dépôt GitHub.
2. Sur https://share.streamlit.io, créer une application à partir de ce dépôt, fichier principal `app.py`.
3. Dans les réglages avancés (Advanced settings), choisir Python 3.12.

## Remarque sur la sécurité

La connexion est une démonstration : les identifiants sont écrits dans `app.py`.
Ne pas réutiliser ce mot de passe ailleurs et ne pas protéger de données sensibles avec.
