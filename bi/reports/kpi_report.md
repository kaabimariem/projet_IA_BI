# Rapport KPI — Analyse des Réseaux Sociaux

Ce fichier est un placeholder pour le rapport KPI PDF.

## Comment générer le rapport

Le rapport PDF sera généré automatiquement après :

1. Avoir exécuté `python ia/src/train_model.py`
2. Avoir exécuté `python bi/data/generate_bi_dataset.py`
3. Avoir configuré Power BI Desktop avec `bi/data/bi_dataset.csv`

## KPIs principaux

| KPI | Description |
|-----|-------------|
| Total Publications | Nombre total de posts analysés |
| Taux de Sentiment Positif | % de publications positives |
| Engagement Moyen | Score moyen (0-100) |
| Top Hashtag | Hashtag le plus utilisé |
| Plateforme Leader | Plateforme avec le plus d'engagement |
| Accuracy du Modèle IA | Performance du modèle de sentiment |

## Génération automatique du PDF

```bash
# Optionnel : générer un rapport PDF avec reportlab
pip install reportlab
python bi/reports/generate_report.py
```
