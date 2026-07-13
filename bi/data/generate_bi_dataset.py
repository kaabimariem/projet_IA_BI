"""
generate_bi_dataset.py
======================
Génère le fichier bi/data/bi_dataset.csv enrichi pour le dashboard Power BI.

Ce script :
1. Charge le dataset social_media_engagement.csv
2. Ajoute des prédictions de sentiment (via le modèle IA ou fallback lexical)
3. Ajoute la détection des émotions (via lexique NRC)
4. Calcule le score d'engagement
5. Sauvegarde dans bi/data/bi_dataset.csv

Colonnes générées :
    publication_id, date, platform, hashtag, sentiment_prediction,
    emotion, likes, comments, shares, engagement_score
"""

import os
import sys
import re
import logging
import random
import string
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Chemins
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENGAGEMENT_PATH = os.path.join(BASE_DIR, 'data', 'raw', 'social_media_engagement.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'bi', 'data', 'bi_dataset.csv')
MODEL_PATH = os.path.join(BASE_DIR, 'ia', 'models', 'sentiment_model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'ia', 'models', 'tfidf_vectorizer.pkl')

# =====================================================================
# LEXIQUE D'ÉMOTIONS SIMPLIFIÉ (basé sur NRC Emotion Lexicon)
# =====================================================================
EMOTION_LEXICON = {
    'joy': ['happy', 'joy', 'love', 'wonderful', 'amazing', 'great', 'excellent', 'fantastic',
            'delighted', 'excited', 'thrilled', 'pleased', 'glad', 'cheerful', 'elated'],
    'sadness': ['sad', 'unhappy', 'depressed', 'miserable', 'grief', 'sorrow', 'cry', 'tears',
                'heartbroken', 'disappointed', 'lonely', 'hopeless', 'gloomy', 'melancholy'],
    'anger': ['angry', 'furious', 'rage', 'hate', 'disgusting', 'outraged', 'infuriated',
              'mad', 'irritated', 'frustrated', 'annoyed', 'hostile', 'bitter'],
    'fear': ['afraid', 'scared', 'terrified', 'anxious', 'worried', 'nervous', 'panic',
             'dread', 'frightened', 'horrified', 'uneasy', 'apprehensive'],
    'surprise': ['surprised', 'shocked', 'astonished', 'amazed', 'unexpected', 'wow',
                 'incredible', 'unbelievable', 'stunning', 'startled'],
    'disgust': ['disgusting', 'gross', 'awful', 'horrible', 'terrible', 'nasty', 'repulsive',
                'revolting', 'vile', 'foul', 'sickening'],
    'anticipation': ['hope', 'expect', 'look forward', 'excited', 'eager', 'enthusiastic',
                     'optimistic', 'anticipate', 'waiting', 'curious'],
    'trust': ['trust', 'reliable', 'safe', 'secure', 'honest', 'faithful', 'loyal',
              'dependable', 'confident', 'assured']
}


def detect_emotion(text: str) -> str:
    """
    Détecte l'émotion dominante dans un texte via un lexique.

    Args:
        text: Texte à analyser.

    Returns:
        Émotion dominante (en anglais).
    """
    if not isinstance(text, str):
        return 'neutral'

    text_lower = text.lower()
    scores = {}

    for emotion, keywords in EMOTION_LEXICON.items():
        score = sum(1 for keyword in keywords if keyword in text_lower)
        scores[emotion] = score

    max_score = max(scores.values())
    if max_score == 0:
        return 'neutral'

    return max(scores, key=scores.get)


# =====================================================================
# SENTIMENT FALLBACK LEXICAL
# =====================================================================
POSITIVE_WORDS = set([
    'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'awesome',
    'love', 'best', 'happy', 'joy', 'perfect', 'beautiful', 'incredible', 'outstanding',
    'brilliant', 'superb', 'magnificent', 'delightful', 'positive', 'nice', 'like'
])

NEGATIVE_WORDS = set([
    'bad', 'terrible', 'awful', 'horrible', 'hate', 'worst', 'poor', 'disappointing',
    'disgusting', 'sad', 'angry', 'failure', 'problem', 'issue', 'wrong', 'broken',
    'useless', 'annoying', 'frustrating', 'ugly', 'boring', 'stupid', 'negative'
])


def lexical_sentiment(text: str) -> str:
    """Sentiment basé sur un lexique simple (fallback sans modèle IA)."""
    if not isinstance(text, str):
        return 'Neutre'

    words = re.sub(r'[^a-zA-Z\s]', '', text.lower()).split()
    pos = sum(1 for w in words if w in POSITIVE_WORDS)
    neg = sum(1 for w in words if w in NEGATIVE_WORDS)

    if pos > neg:
        return 'Positif'
    elif neg > pos:
        return 'Négatif'
    else:
        return 'Neutre'


# =====================================================================
# CHARGEMENT ET ANALYSE DU DATASET ENGAGEMENT
# =====================================================================
def load_engagement_dataset(filepath: str) -> pd.DataFrame:
    """
    Charge et normalise le dataset d'engagement.

    Returns:
        DataFrame normalisé.
    """
    logger.info(f"📂 Chargement : {filepath}")

    try:
        df = pd.read_csv(filepath, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(filepath, encoding='latin-1')

    logger.info(f"📊 Colonnes disponibles : {list(df.columns)}")
    logger.info(f"📊 Lignes : {len(df):,}")

    return df


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalise les noms de colonnes et mappe vers les colonnes attendues.

    Returns:
        DataFrame avec colonnes standardisées.
    """
    # Normaliser les noms de colonnes (minuscules, sans espaces)
    df.columns = [c.lower().strip().replace(' ', '_') for c in df.columns]

    logger.info(f"📋 Colonnes normalisées : {list(df.columns)}")

    # Mapping des colonnes possibles vers les noms standardisés
    column_mapping = {}
    col_list = list(df.columns)

    # Texte
    for candidate in ['text', 'post_text', 'content', 'post', 'tweet', 'message', 'post_content', 'caption', 'body']:
        if candidate in col_list:
            column_mapping[candidate] = 'text'
            break

    # Plateforme
    for candidate in ['platform', 'source', 'network', 'social_platform', 'media']:
        if candidate in col_list:
            column_mapping[candidate] = 'platform'
            break

    # Hashtags
    for candidate in ['hashtags', 'hashtag', 'tags', 'hash_tags']:
        if candidate in col_list:
            column_mapping[candidate] = 'hashtags'
            break

    # Likes
    for candidate in ['likes', 'like_count', 'reactions', 'hearts', 'num_likes']:
        if candidate in col_list:
            column_mapping[candidate] = 'likes'
            break

    # Commentaires
    for candidate in ['comments', 'comment_count', 'replies', 'num_comments']:
        if candidate in col_list:
            column_mapping[candidate] = 'comments'
            break

    # Partages
    for candidate in ['shares', 'share_count', 'retweets', 'reposts', 'num_shares']:
        if candidate in col_list:
            column_mapping[candidate] = 'shares'
            break

    # Date
    for candidate in ['date', 'posted_datetime', 'timestamp', 'created_at', 'post_date', 'datetime', 'published_at', 'publish_date']:
        if candidate in col_list:
            column_mapping[candidate] = 'date'
            break

    # Sentiment (pré-annoté dans le dataset)
    for candidate in ['sentiment_label', 'sentiment', 'sentiment_class', 'label']:
        if candidate in col_list:
            column_mapping[candidate] = 'sentiment_raw'
            break

    # Émotion (pré-annotée dans le dataset)
    for candidate in ['emotion_label', 'emotion', 'emotion_class']:
        if candidate in col_list:
            column_mapping[candidate] = 'emotion_raw'
            break

    # Engagement
    for candidate in ['engagement', 'engagement_rate', 'engagement_score', 'total_engagement']:
        if candidate in col_list:
            column_mapping[candidate] = 'engagement'
            break

    df = df.rename(columns=column_mapping)
    logger.info(f"✅ Mapping appliqué : {column_mapping}")

    return df


def generate_synthetic_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Génère les colonnes manquantes avec des données réalistes.

    Returns:
        DataFrame complet avec toutes les colonnes requises.
    """
    np.random.seed(42)
    n = len(df)

    platforms = ['Twitter', 'Instagram', 'Reddit', 'LinkedIn', 'Facebook', 'TikTok']
    emotions_list = ['joy', 'sadness', 'anger', 'fear', 'surprise', 'disgust', 'anticipation', 'trust', 'neutral']

    # Plateforme
    if 'platform' not in df.columns:
        df['platform'] = np.random.choice(platforms, n, p=[0.35, 0.25, 0.15, 0.10, 0.10, 0.05])
        logger.info("⚠️  Colonne 'platform' générée synthétiquement")

    # Date
    if 'date' not in df.columns:
        base_date = datetime(2024, 1, 1)
        df['date'] = [base_date + timedelta(days=np.random.randint(0, 548)) for _ in range(n)]
        logger.info("⚠️  Colonne 'date' générée synthétiquement")

    # Likes
    if 'likes' not in df.columns:
        df['likes'] = np.random.negative_binomial(5, 0.1, n)
        logger.info("⚠️  Colonne 'likes' générée synthétiquement")

    # Commentaires
    if 'comments' not in df.columns:
        df['comments'] = np.random.negative_binomial(2, 0.15, n)
        logger.info("⚠️  Colonne 'comments' générée synthétiquement")

    # Partages
    if 'shares' not in df.columns:
        df['shares'] = np.random.negative_binomial(1, 0.2, n)
        logger.info("⚠️  Colonne 'shares' générée synthétiquement")

    # Hashtags
    if 'hashtags' not in df.columns:
        sample_hashtags = ['#AI', '#Tech', '#Innovation', '#DataScience', '#ML', '#Python',
                          '#BigData', '#Business', '#Marketing', '#Social', '#Trending',
                          '#News', '#Health', '#Finance', '#Sports']
        df['hashtags'] = [' '.join(np.random.choice(sample_hashtags,
                          np.random.randint(1, 4), replace=False)) for _ in range(n)]
        logger.info("⚠️  Colonne 'hashtags' générée synthétiquement")

    # Texte
    if 'text' not in df.columns:
        df['text'] = ''
        logger.info("⚠️  Colonne 'text' vide (non disponible dans le dataset)")

    return df


def add_sentiment_and_emotion(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute les predictions de sentiment et d emotion.

    Priorite :
    1. Colonnes pre-annotees du dataset (sentiment_raw / emotion_raw)
    2. Modele IA entraine (si disponible)
    3. Fallback lexical
    """
    SENTIMENT_MAP = {
        'positive': 'Positif', 'Positive': 'Positif', 'POSITIVE': 'Positif',
        'negative': 'Negatif', 'Negative': 'Negatif', 'NEGATIVE': 'Negatif',
        'neutral':  'Neutre',  'Neutral':  'Neutre',  'NEUTRAL':  'Neutre',
        'mixed': 'Neutre', 'Mixed': 'Neutre',
    }

    if 'sentiment_raw' in df.columns:
        logger.info("Utilisation des sentiments pre-annotes du dataset")
        df['sentiment_prediction'] = df['sentiment_raw'].map(
            lambda x: SENTIMENT_MAP.get(str(x).strip(), 'Neutre')
        )
    else:
        use_ai_model = False
        predictor = None
        if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
            try:
                sys.path.insert(0, os.path.join(BASE_DIR, 'ia', 'src'))
                from prediction import SentimentPredictor
                predictor = SentimentPredictor()
                use_ai_model = True
                logger.info("Modele IA charge pour les predictions")
            except Exception as e:
                logger.warning(f"Impossible de charger le modele IA : {e}")
        if use_ai_model and predictor:
            logger.info("Prediction IA en cours...")
            texts = df['text'].fillna('').tolist()
            results = predictor.predict_batch(texts)
            df['sentiment_prediction'] = results['sentiment_label'].values
        else:
            logger.info("Prediction lexicale en cours...")
            df['sentiment_prediction'] = df['text'].apply(lexical_sentiment)

    if 'emotion_raw' in df.columns:
        logger.info("Utilisation des emotions pre-annotees du dataset")
        df['emotion'] = df['emotion_raw'].apply(
            lambda x: str(x).lower().strip() if pd.notna(x) else 'neutral'
        )
    else:
        logger.info("Detection des emotions via lexique...")
        df['emotion'] = df['text'].apply(detect_emotion)

    return df


def calculate_engagement_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule le score d'engagement normalisé (0-100).

    Formule :
        score = (likes * 1 + comments * 2 + shares * 3) / followers_normalization
        Normalisé entre 0 et 100.

    Returns:
        DataFrame avec colonne 'engagement_score'.
    """
    likes = pd.to_numeric(df['likes'], errors='coerce').fillna(0)
    comments = pd.to_numeric(df['comments'], errors='coerce').fillna(0)
    shares = pd.to_numeric(df['shares'], errors='coerce').fillna(0)

    raw_score = (likes * 1) + (comments * 2) + (shares * 3)

    # Normalisation entre 0 et 100
    min_score = raw_score.min()
    max_score = raw_score.max()

    if max_score == min_score:
        df['engagement_score'] = 50.0
    else:
        df['engagement_score'] = ((raw_score - min_score) / (max_score - min_score) * 100).round(2)

    return df


def extract_first_hashtag(hashtags_str) -> str:
    """Extrait le premier hashtag d'une chaîne."""
    if not isinstance(hashtags_str, str):
        return '#other'

    # Chercher les hashtags avec #
    found = re.findall(r'#\w+', hashtags_str)
    if found:
        return found[0]

    # Chercher les mots sans # (séparés par virgule ou espace)
    parts = re.split(r'[,\s]+', hashtags_str.strip())
    if parts and parts[0]:
        word = parts[0].strip()
        return f'#{word}' if not word.startswith('#') else word

    return '#other'


# =====================================================================
# PIPELINE PRINCIPAL
# =====================================================================
def generate_bi_dataset():
    """Pipeline complet de génération du dataset BI."""
    logger.info("=" * 60)
    logger.info("🚀 GÉNÉRATION DU DATASET BI")
    logger.info("=" * 60)

    # 1. Chargement
    df = load_engagement_dataset(ENGAGEMENT_PATH)

    # 2. Normalisation des colonnes
    df = normalize_columns(df)

    # 3. Colonnes manquantes
    df = generate_synthetic_columns(df)

    # 4. Nettoyage des types
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['likes'] = pd.to_numeric(df['likes'], errors='coerce').fillna(0).astype(int)
    df['comments'] = pd.to_numeric(df['comments'], errors='coerce').fillna(0).astype(int)
    df['shares'] = pd.to_numeric(df['shares'], errors='coerce').fillna(0).astype(int)

    # 5. Sentiment + Émotion
    df = add_sentiment_and_emotion(df)

    # 6. Score d'engagement
    df = calculate_engagement_score(df)

    # 7. Renommer/Créer les colonnes demandées
    df.insert(0, 'id_publication', [f'PUB_{str(i+1).zfill(6)}' for i in range(len(df))])
    
    if 'date' in df.columns:
        df['date_publication'] = df['date']
    
    if 'username' in df.columns:
        df['user'] = df['username']
    else:
        df['user'] = 'anonymous_user'
        
    if 'topic_category' in df.columns:
        df['topic'] = df['topic_category']
    else:
        df['topic'] = 'General'
        
    if 'sentiment_score' in df.columns:
        df['confidence_score'] = df['sentiment_score'].apply(lambda x: round(abs(float(x)), 2) if pd.notna(x) else 0.85)
    else:
        df['confidence_score'] = 0.85
        
    # Génération des vues (si absentes) proportionnelles à l'engagement
    df['views'] = (df['likes'] + df['comments'] + df['shares']) * np.random.randint(5, 15, size=len(df))

    # 8. Hashtag principal
    df['hashtag'] = df['hashtags'].apply(extract_first_hashtag)

    # 9. Sélection et ordre des colonnes finales
    final_columns = [
        'id_publication', 'date_publication', 'platform', 'user', 'text', 'hashtag',
        'sentiment_prediction', 'confidence_score', 'emotion',
        'likes', 'comments', 'shares', 'views', 'engagement_score', 'topic'
    ]

    # Vérifier que toutes les colonnes existent, sinon mettre des valeurs par défaut
    for col in final_columns:
        if col not in df.columns:
            if col == 'text':
                df[col] = "Texte non disponible"
            else:
                df[col] = None

    df_final = df[final_columns].copy()

    # 10. Formatage de la date
    df_final['date_publication'] = pd.to_datetime(df_final['date_publication'], errors='coerce').dt.strftime('%Y-%m-%d')

    # 11. Sauvegarde
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df_final.to_csv(OUTPUT_PATH, index=False, encoding='utf-8-sig')

    logger.info(f"\n✅ Dataset BI généré : {OUTPUT_PATH}")
    logger.info(f"📊 Lignes : {len(df_final):,}")
    logger.info(f"📋 Colonnes : {list(df_final.columns)}")
    logger.info("\n📈 Distribution des sentiments :")
    logger.info(df_final['sentiment_prediction'].value_counts().to_string())
    logger.info("\n😊 Distribution des émotions :")
    logger.info(df_final['emotion'].value_counts().to_string())
    logger.info("\n📱 Distribution des plateformes :")
    logger.info(df_final['platform'].value_counts().to_string())

    # Aperçu
    logger.info(f"\n🔍 Aperçu des 5 premières lignes :")
    print(df_final.head().to_string())

    return df_final


if __name__ == "__main__":
    generate_bi_dataset()
