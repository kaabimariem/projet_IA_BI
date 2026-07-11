# 📊 Guide de Construction du Dashboard Power BI : AI Social Media Analytics

Ce document vous guide pas-à-pas pour recréer le fichier `AI_Social_Media_Analytics.pbix` exactement selon les spécifications. En raison de la nature propriétaire du format `.pbix`, ce fichier doit être construit manuellement dans l'interface de Power BI Desktop.

---

## ÉTAPE 1 : Importation et Nettoyage des Données (Power Query)

1. Ouvrez **Power BI Desktop**.
2. Sur l'écran d'accueil, cliquez sur **Obtenir les données** (Get Data) > **Texte/CSV**.
3. Naviguez vers le fichier : `bi/data/bi_dataset.csv`.
4. Cliquez sur **Transformer les données** (Transform Data) pour ouvrir Power Query Editor.

### Nettoyage dans Power Query :
- **Vérification des Types :**
  - Assurez-vous que `date_publication` est de type **Date**.
  - `likes`, `comments`, `shares`, `views` doivent être de type **Nombre entier** (Whole Number).
  - `engagement_score` et `confidence_score` de type **Nombre décimal** (Decimal Number).
- **Valeurs nulles :** Power Query remplacera automatiquement les vides. Filtrez les lignes où `id_publication` est vide si nécessaire.
- Cliquez sur **Fermer et Appliquer** (Close & Apply) en haut à gauche.

---

## ÉTAPE 2 : Création du Modèle de Données (Schéma en Étoile)

Vous avez importé la table `bi_dataset`. Nous allons la considérer comme notre table de faits principale et créer des tables de dimensions.

### Créer la table Dim_Date
1. Allez dans la vue **Modélisation** (Modeling) > **Nouvelle Table** (New Table).
2. Entrez le code DAX suivant :
```dax
Dim_Date = 
ADDCOLUMNS(
    CALENDAR(MIN(bi_dataset[date_publication]), MAX(bi_dataset[date_publication])),
    "Année", YEAR([Date]),
    "Mois", FORMAT([Date], "MMMM"),
    "NoMois", MONTH([Date]),
    "Jour", DAY([Date])
)
```

*(Note: Power BI va générer implicitement les dimensions Plateforme, Sentiment et Émotion via les colonnes existantes dans le dataset `bi_dataset`. Si vous souhaitez des tables physiques séparées pour les dimensions, vous pouvez faire `Dim_Platform = DISTINCT(bi_dataset[platform])` etc., mais l'utilisation directe depuis la table de faits est souvent suffisante pour ce volume de données).*

### Créer les Relations
Dans la vue **Modèle** (Model view) :
- Reliez `Dim_Date[Date]` à `bi_dataset[date_publication]`.

---

## ÉTAPE 3 : Création des Mesures DAX

Allez dans **Nouvelle Mesure** (New Measure) sous l'onglet Modélisation et créez les mesures suivantes dans la table `bi_dataset` :

**1. Nombre Publications**
```dax
Nombre Publications = COUNT(bi_dataset[id_publication])
```

**2. Total Likes**
```dax
Total Likes = SUM(bi_dataset[likes])
```

**3. Total Commentaires**
```dax
Total Commentaires = SUM(bi_dataset[comments])
```

**4. Total Partages**
```dax
Total Partages = SUM(bi_dataset[shares])
```

**5. Engagement Moyen**
```dax
Engagement Moyen = AVERAGE(bi_dataset[engagement_score])
```

**6. Sentiment Positif %**
```dax
Sentiment Positif % = 
DIVIDE(
    CALCULATE([Nombre Publications], bi_dataset[sentiment_prediction] = "Positif"),
    [Nombre Publications],
    0
)
```

**7. Sentiment Négatif %**
```dax
Sentiment Négatif % = 
DIVIDE(
    CALCULATE([Nombre Publications], bi_dataset[sentiment_prediction] = "Negatif" || bi_dataset[sentiment_prediction] = "Négatif"),
    [Nombre Publications],
    0
)
```

---

## ÉTAPE 4 : Design du Dashboard (5 Pages)

En bas, ajoutez 5 pages et renommez-les comme suit :

### 1️⃣ PAGE 1 : EXECUTIVE OVERVIEW
- **Titre (Zone de texte) :** AI Social Media Analytics Dashboard
- **Logo :** Insérez une image pour représenter l'IA (si disponible).
- **KPI Cards (Visuel : Carte) :** Ajoutez 5 cartes alignées en haut.
  - Champ : `Nombre Publications`
  - Champ : `Total Likes`
  - Champ : `Total Commentaires`
  - Champ : `Total Partages`
  - Champ : `Engagement Moyen`
- **Graphique 1 (Line Chart) :** Évolution des publications
  - Axe X : `Dim_Date[Date]` ou `Dim_Date[Mois]`
  - Axe Y : `Nombre Publications`
- **Graphique 2 (Donut Chart) :** Répartition des plateformes
  - Légende : `bi_dataset[platform]`
  - Valeurs : `Nombre Publications`
- **Graphique 3 (Column Chart) :** Engagement par plateforme
  - Axe X : `bi_dataset[platform]`
  - Axe Y : `Total Likes`, `Total Commentaires`, `Total Partages` (en clustered column)

### 2️⃣ PAGE 2 : SENTIMENT ANALYSIS
- **Graphique 1 (Pie Chart) :** Sentiment Distribution
  - Légende : `bi_dataset[sentiment_prediction]`
  - Valeurs : `Nombre Publications`
  - *Couleurs suggérées : Positif=Vert, Négatif=Rouge, Neutre=Gris.*
- **Graphique 2 (Line Chart) :** Évolution des sentiments
  - Axe X : `Dim_Date[Date]`
  - Axe Y : `Nombre Publications`
  - Légende : `bi_dataset[sentiment_prediction]`
- **Graphique 3 (Stacked Column Chart) :** Sentiment par plateforme
  - Axe X : `bi_dataset[platform]`
  - Axe Y : `Nombre Publications`
  - Légende : `bi_dataset[sentiment_prediction]`
- **KPI Card :** Score moyen de confiance du modèle IA
  - Champ : Moyenne de `bi_dataset[confidence_score]`

### 3️⃣ PAGE 3 : EMOTION ANALYSIS
- **Graphique 1 (Bar Chart) :** Répartition des émotions
  - Axe Y : `bi_dataset[emotion]`
  - Axe X : `Nombre Publications`
- **Graphique 2 (Donut Chart) :** Part des émotions
  - Légende : `bi_dataset[emotion]`
  - Valeurs : `Nombre Publications`
- **Table / Matrix :** Top émotions par plateforme
  - Lignes : `bi_dataset[platform]`
  - Colonnes : `bi_dataset[emotion]`
  - Valeurs : `Nombre Publications`

### 4️⃣ PAGE 4 : TREND ANALYSIS
- **Graphique 1 (Bar Chart) :** Top Hashtags
  - Axe Y : `bi_dataset[hashtag]`
  - Axe X : `Nombre Publications`
  - *Note: Filtrez le Top N (ex: Top 10) dans le panneau Filtres.*
- **Graphique 2 (Word Cloud) :** 
  - *Note: Vous devez importer le visuel "Word Cloud" depuis le marché visuel de Power BI (Get more visuals).*
  - Champ : `bi_dataset[hashtag]`
  - Valeurs : `Nombre Publications`
- **Graphique 3 (Line Chart) :** Évolution des sujets tendances
  - Axe X : `Dim_Date[Date]`
  - Axe Y : `Nombre Publications`
  - Légende : `bi_dataset[topic]`

### 5️⃣ PAGE 5 : ENGAGEMENT ANALYSIS
- **Table (Visuel Tableau) :** Top publications
  - Champs : `id_publication`, `platform`, `sentiment_prediction`, `likes`, `comments`, `shares`
  - *Triez par `likes` décroissant.*
- **Comparaison (Clustered Bar Chart) :** Plateformes
  - Axe Y : `bi_dataset[platform]`
  - Axe X : `Engagement Moyen`
- **Analyse des périodes (Matrix) :**
  - Lignes : Jour de la semaine (Créez une colonne calculée `JourSemaine = FORMAT(bi_dataset[date_publication], "dddd")`)
  - Valeurs : `Engagement Moyen`

---

## ÉTAPE 5 : Interaction et Thème

- **Filtres (Slicers) :** Sur la gauche ou le haut du rapport, ajoutez des visuels "Segment" (Slicer) pour :
  - `Dim_Date[Date]` (Slicer de type Plage de dates)
  - `bi_dataset[platform]`
  - `bi_dataset[sentiment_prediction]`
  - `bi_dataset[emotion]`
  - `bi_dataset[hashtag]`
- Allez dans l'onglet **Affichage** (View), cliquez sur **Thèmes** et choisissez un thème professionnel adapté au Data Analytics (ex: "Innovate" ou un thème sombre si préféré).

---

## ÉTAPE 6 : Sauvegarde
Allez dans `Fichier` > `Enregistrer sous`, et enregistrez le fichier sous le nom `AI_Social_Media_Analytics.pbix` dans le dossier `bi/dashboard/` de votre projet.
