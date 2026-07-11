# 🤖 Projet IA + BI + Web — Analyse Intelligente des Réseaux Sociaux

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?style=for-the-badge&logo=fastapi)
![Angular](https://img.shields.io/badge/Angular-17+-red?style=for-the-badge&logo=angular)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?style=for-the-badge&logo=powerbi)

**Plateforme complète combinant Intelligence Artificielle (NLP / Machine Learning), Business Intelligence (décisionnel) et Interface Web (FastAPI + Angular) pour l'analyse des réseaux sociaux.**

</div>

---

## 📋 Présentation du Projet

Ce projet propose une solution de bout en bout pour capturer, traiter, enrichir et visualiser les données de publications issues de divers réseaux sociaux (Twitter, Instagram, Reddit, YouTube) :
1. **Intelligence Artificielle** : Pipeline de traitement de texte NLP et entraînement de classificateurs supervisés pour prédire le sentiment.
2. **Business Intelligence** : Modélisation des indicateurs de performance (likes, commentaires, partages) et score d'engagement dans Power BI.
3. **API REST FastAPI** : Serveur backend exposant les statistiques décisionnelles et la prédiction de sentiments en direct.
4. **Dashboard Web Angular 17+** : Interface moderne (thème sombre, responsive, graphiques dynamiques) pour le pilotage stratégique et l'interrogation de l'IA.

---

## 🏗️ Architecture Technique

```
┌────────────────────────────────────────────────────────────────────────┐
│                              APPLICATION WEB                           │
├───────────────────────┬───────────────────────┬────────────────────────┤
│     1. SOURCE DATA    │    2. BACKEND API     │    3. FRONTEND WEB     │
│                       │                       │                        │
│   bi_dataset.csv      │    FastAPI (Python)   │    Angular 17+         │
│   (2,200 posts)       │    ├── /api/sentiments│    ├── Dashboard (KPIs)│
│                       │    ├── /api/emotions  │    ├── Analyse Live    │
│   NLP Sentiment Model │    ├── /api/hashtags  │    ├── Trends & Tags   │
│   (LinearSVC .pkl)    │    └── /api/predict   │    └── Reports         │
└───────────────────────┴───────────────────────┴────────────────────────┘
```

---

## 🚀 Guide de Démarrage Rapide

### Étape 1 : Installer les Dépendances Générales
À la racine du projet :
```bash
pip install -r requirements.txt
```

### Étape 2 : Lancer l'API REST Backend (FastAPI)
```bash
# Se placer à la racine
uvicorn backend.app:app --reload --port 8000
```
L'API démarre sur [http://localhost:8000/](http://localhost:8000/). Accédez à la documentation Swagger interactive sur [http://localhost:8000/docs](http://localhost:8000/docs).

### Étape 3 : Démarrer le Frontend Angular
Dans un second terminal, accédez au répertoire de l'application Angular :
```bash
cd frontend-angular
npm install
npm start
```
Ouvrez votre navigateur sur [http://localhost:4200/](http://localhost:4200/).

---

## 📁 Structure Générale du Dépôt

```
projet_ia_bi/
├── backend/                 # API FastAPI (Python)
│   ├── app.py               # Serveur REST principal
│   └── requirements.txt     # Dépendances API (fastapi, uvicorn...)
│
├── frontend-angular/        # Interface Utilisateur (Angular 17+)
│   ├── src/                 # Code source TypeScript / HTML / CSS
│   └── README.md            # Guide spécifique Angular
│
├── ia/                      # Notebooks et source du pipeline IA
│   ├── src/                 # Modèles de traitement textuel
│   └── models/              # Fichiers de modèles sérialisés (.pkl)
│
├── bi/                      # Décisionnel / Fichiers Power BI
│   ├── dashboard/           # Modèles de rapports Power BI
│   └── data/                # bi_dataset.csv enrichi
│
├── README.md                # Documentation générale
└── requirements.txt         # Dépendances globales de l'environnement
```
