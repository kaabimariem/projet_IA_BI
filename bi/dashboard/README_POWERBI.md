# 📊 Guide Power BI — Dashboard Analyse Réseaux Sociaux

Ce guide vous explique comment configurer le dashboard Power BI à partir du fichier `bi/data/bi_dataset.csv`.

---

## 📋 Prérequis

- **Power BI Desktop** installé (gratuit) : [Télécharger ici](https://powerbi.microsoft.com/fr-fr/desktop/)
- Le fichier `bi/data/bi_dataset.csv` généré via `python bi/data/generate_bi_dataset.py`

---

## 🚀 Étape 1 — Importer les données

1. Ouvrir **Power BI Desktop**
2. Cliquer sur **"Obtenir des données"** → **"Texte/CSV"**
3. Sélectionner `bi/data/bi_dataset.csv`
4. Vérifier l'aperçu et cliquer **"Charger"**

---

## 🔧 Étape 2 — Préparer les données (Power Query)

1. Aller dans **"Transformer les données"** (Power Query Editor)

### Vérifications à effectuer :

| Colonne | Type attendu |
|---------|-------------|
| `publication_id` | Texte |
| `date` | Date |
| `platform` | Texte |
| `hashtag` | Texte |
| `sentiment_prediction` | Texte |
| `emotion` | Texte |
| `likes` | Nombre entier |
| `comments` | Nombre entier |
| `shares` | Nombre entier |
| `engagement_score` | Nombre décimal |

2. Créer une colonne **Mois** : `Format([date], "YYYY-MM")`
3. Créer une colonne **Année** : `Date.Year([date])`
4. Cliquer **"Fermer et appliquer"**

---

## 📐 Étape 3 — Créer les Mesures DAX

Dans le panneau **Champs**, créer les mesures suivantes :

### Mesures de base

```dax
Total Publications = COUNTROWS('bi_dataset')

Total Likes = SUM('bi_dataset'[likes])

Total Commentaires = SUM('bi_dataset'[comments])

Total Partages = SUM('bi_dataset'[shares])

Engagement Moyen = AVERAGE('bi_dataset'[engagement_score])

Engagement Total = [Total Likes] + [Total Commentaires] + [Total Partages]
```

### Mesures de sentiment

```dax
% Positif = 
DIVIDE(
    COUNTROWS(FILTER('bi_dataset', 'bi_dataset'[sentiment_prediction] = "Positif")),
    [Total Publications],
    0
) * 100

% Négatif = 
DIVIDE(
    COUNTROWS(FILTER('bi_dataset', 'bi_dataset'[sentiment_prediction] = "Négatif")),
    [Total Publications],
    0
) * 100

% Neutre = 
DIVIDE(
    COUNTROWS(FILTER('bi_dataset', 'bi_dataset'[sentiment_prediction] = "Neutre")),
    [Total Publications],
    0
) * 100
```

---

## 📄 Étape 4 — Créer les 4 Pages

### Page 1 — Vue Générale 🏠

**Disposition recommandée :**

1. **4 cartes KPI** (en haut) :
   - `Total Publications`
   - `Total Likes`
   - `Total Commentaires`
   - `Engagement Moyen`

2. **Graphique en anneau** : Répartition des sentiments (`sentiment_prediction`)

3. **Graphique en barres** : Publications par plateforme (`platform`)

4. **Graphique en courbes** : Évolution des publications dans le temps (`date`)

**Configuration des couleurs** :
- Fond : `#0d1117` (mode sombre)
- Accent principal : `#4C9BE8`
- Positif : `#2ECC71`
- Négatif : `#E85C45`
- Neutre : `#F39C12`

---

### Page 2 — Analyse des Sentiments 💬

1. **Graphique en secteurs** :
   - Données : `sentiment_prediction` (Compter)
   - Couleurs : Vert (Positif), Rouge (Négatif), Gris (Neutre)

2. **Graphique en courbes** : Évolution des sentiments dans le temps
   - Axe X : `date` (par mois)
   - Axe Y : `Count of publication_id`
   - Légende : `sentiment_prediction`

3. **Histogramme groupé** : Sentiment par plateforme
   - Axe X : `platform`
   - Axe Y : Nombre de publications
   - Légende : `sentiment_prediction`

4. **Tableau** : Top 10 des émotions (`emotion`)

---

### Page 3 — Analyse des Tendances 📈

1. **Graphique en barres horizontales** : Top 20 hashtags
   - Axe Y : `hashtag`
   - Axe X : Nombre de publications
   - Trier par décroissant

2. **Nuage de mots (Word Cloud)** :
   - Installer le visuel **Word Cloud** depuis AppSource
   - Catégorie : `hashtag`
   - Taille : `Total Likes`

3. **Tableau des tendances** :
   - Hashtag | Publications | Likes | Engagement Moyen
   - Trier par Engagement Moyen (décroissant)

4. **Graphique en courbes** : Évolution mensuelle des hashtags populaires

---

### Page 4 — Analyse Engagement 🚀

1. **Tableau Top Publications** :
   - Colonnes : `publication_id`, `platform`, `hashtag`, `likes`, `comments`, `shares`, `engagement_score`
   - Trier par `engagement_score` (décroissant)
   - Afficher Top 20

2. **Graphique en barres groupées** : Comparaison Twitter / Instagram / Reddit
   - Axe X : `platform`
   - Axe Y : `engagement_score` (Moyenne)
   - Couleurs distinctes par plateforme

3. **Graphique en courbes** : Évolution mensuelle de l'engagement
   - Axe X : `date` (par mois)
   - Axe Y : `Engagement Moyen`
   - Légende : `platform`

4. **Graphique en nuage de points** :
   - Axe X : `likes`
   - Axe Y : `shares`
   - Taille : `comments`
   - Couleur : `platform`

---

## 🎨 Étape 5 — Mise en Forme

### Thème recommandé

1. Aller dans **Affichage** → **Thèmes**
2. Personnaliser :
   - Fond de page : `#0d1117`
   - Texte : `#e6edf3`
   - Accent : `#4C9BE8`

### Filtres globaux

Ajouter des **Slicers** (filtres) sur chaque page :
- `platform` (filtre par plateforme)
- `date` (filtre par période)
- `sentiment_prediction` (filtre par sentiment)

---

## 💾 Étape 6 — Sauvegarder

1. **Fichier** → **Enregistrer**
2. Nommer : `social_media_dashboard.pbix`
3. Sauvegarder dans : `bi/dashboard/`

---

## 🔄 Actualisation des Données

Pour mettre à jour le dashboard avec de nouvelles données :

1. Exécuter : `python bi/data/generate_bi_dataset.py`
2. Dans Power BI Desktop : **Accueil** → **Actualiser**

---

## 📤 Publication (optionnel)

Pour partager le dashboard :
1. Créer un compte **Power BI Service** (gratuit)
2. **Fichier** → **Publier** → **Publier sur Power BI**
3. Partager le lien avec votre équipe

---

> 💡 **Astuce** : Pour une mise à jour automatique, configurez une **passerelle de données** dans Power BI Service.
