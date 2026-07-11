# Placeholder — Dashboard Power BI

Ce fichier est un placeholder pour `social_media_dashboard.pbix`.

## Comment créer le dashboard

1. Installer Power BI Desktop : https://powerbi.microsoft.com/fr-fr/desktop/
2. Lire le guide complet : `bi/dashboard/README_POWERBI.md`
3. Importer `bi/data/bi_dataset.csv`
4. Suivre les étapes de configuration

## Données source

Le dashboard utilise : `bi/data/bi_dataset.csv`

Générer ce fichier avec :
```bash
python bi/data/generate_bi_dataset.py
```

## Structure du Dashboard

- **Page 1** : Vue Générale (KPIs)
- **Page 2** : Analyse des Sentiments
- **Page 3** : Analyse des Tendances
- **Page 4** : Analyse Engagement
