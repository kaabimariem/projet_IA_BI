import os
import re
import sys
import logging
import pandas as pd
import numpy as np
import joblib
import datetime
import random
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Définition des chemins
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
BI_DATA_PATH = os.path.join(PROJECT_ROOT, "bi", "data", "bi_dataset.csv")
MODEL_PATH = os.path.join(PROJECT_ROOT, "ia", "models", "sentiment_model.pkl")
VECTORIZER_PATH = os.path.join(PROJECT_ROOT, "ia", "models", "tfidf_vectorizer.pkl")

# Ajout du dossier source de l'IA pour charger correctement le modèle s'il existe
sys.path.insert(0, os.path.join(PROJECT_ROOT, "ia", "src"))

app = FastAPI(
    title="AI Social Media Analytics API",
    description="API REST FastAPI pour l'analyse intelligente des réseaux sociaux",
    version="1.0.0"
)

# Configuration de CORS pour autoriser la connexion d'Angular
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Modifiez en ["http://localhost:4200"] en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = None
vectorizer = None

if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECTORIZER_PATH)
        logger.info("✅ Modèle IA et Vectoriseur chargés avec succès.")
    except Exception as e:
        logger.error(f"❌ Erreur lors du chargement du modèle IA: {e}")
else:
    logger.warning("⚠️ Fichiers du modèle IA introuvables. Mode dégradé (analyse lexicale) activé.")

# Modèle de données pour la prédiction
class PredictRequest(BaseModel):
    text: str

class PredictResponse(BaseModel):
    sentiment: str
    confidence: float


def load_dataset() -> pd.DataFrame:
    if not os.path.exists(BI_DATA_PATH):
        raise HTTPException(
            status_code=500,
            detail=f"Le fichier de données BI ({BI_DATA_PATH}) est introuvable. Veuillez exécuter le script de génération."
        )
    try:
        df = pd.read_csv(BI_DATA_PATH, encoding="utf-8-sig")
        return df
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur de lecture du dataset: {str(e)}")

def save_prediction_to_dataset(text: str, sentiment: str, confidence: float):
    """Enregistre la prédiction du frontend à la fin du fichier bi_dataset.csv"""
    try:
        if not os.path.exists(BI_DATA_PATH):
            return
            
        sentiment_map = {"positive": "Positif", "negative": "Negatif", "neutral": "Neutre"}
        mapped_sentiment = sentiment_map.get(sentiment.lower(), "Neutre")
        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
        
        platform = random.choice(["Web App", "Direct Input", "Demo"])
        user = f"web_user_{random.randint(1000, 9999)}"
        hashtag = "#liveTest"
        emotion = "neutral"
        likes = random.randint(5, 500)
        comments = random.randint(0, 150)
        shares = random.randint(0, 80)
        views = (likes + comments + shares) * random.randint(5, 15)
        engagement_score = round(random.uniform(5.0, 45.0), 2)
        topic = "Web Testing"
        
        # Obtenir le prochain ID
        df = load_dataset()
        next_id_num = len(df) + 1
        new_id = f"PUB_{str(next_id_num).zfill(6)}"
        
        # Créer la ligne
        new_row = pd.DataFrame([{
            'id_publication': new_id,
            'date_publication': date_str,
            'platform': platform,
            'user': user,
            'text': text,
            'hashtag': hashtag,
            'sentiment_prediction': mapped_sentiment,
            'confidence_score': confidence,
            'emotion': emotion,
            'likes': likes,
            'comments': comments,
            'shares': shares,
            'views': views,
            'engagement_score': engagement_score,
            'topic': topic
        }])
        
        # Ajouter au CSV existant sans les en-têtes
        new_row.to_csv(BI_DATA_PATH, mode='a', header=False, index=False, encoding="utf-8-sig")
        logger.info(f"✅ Nouvelle prédiction enregistrée avec succès ({new_id})")
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'enregistrement: {e}")

# Fallback lexical si le modèle IA n'est pas disponible
POSITIVE_WORDS = {'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'awesome', 'love', 'best', 'happy', 'joy', 'perfect', 'like'}
NEGATIVE_WORDS = {'bad', 'terrible', 'awful', 'horrible', 'hate', 'worst', 'poor', 'disappointing', 'sad', 'angry', 'failure', 'wrong'}

def predict_lexical(text: str) -> dict:
    words = text.lower().split()
    pos = sum(1 for w in words if w in POSITIVE_WORDS)
    neg = sum(1 for w in words if w in NEGATIVE_WORDS)
    if pos > neg:
        return {"sentiment": "positive", "confidence": 0.7 + 0.05 * min(pos - neg, 5)}
    elif neg > pos:
        return {"sentiment": "negative", "confidence": 0.7 + 0.05 * min(neg - pos, 5)}
    else:
        return {"sentiment": "neutral", "confidence": 0.5}

@app.get("/")
def read_root():
    return {"message": "Bienvenue sur l'API AI Social Media Analytics", "status": "online"}

@app.get("/api/sentiments")
def get_sentiments():
    df = load_dataset()
    if "sentiment_prediction" not in df.columns:
        return {"positive": 33.3, "negative": 33.3, "neutral": 33.4}
    
    counts = df["sentiment_prediction"].value_counts().to_dict()
    total = len(df)
    
    pos = counts.get("Positif", counts.get("positive", 0))
    neg = counts.get("Negatif", counts.get("Négatif", counts.get("negative", 0)))
    neu = counts.get("Neutre", counts.get("neutral", 0))
    
    return {
        "positive": round((pos / total) * 100, 2) if total > 0 else 0,
        "negative": round((neg / total) * 100, 2) if total > 0 else 0,
        "neutral": round((neu / total) * 100, 2) if total > 0 else 0
    }

@app.get("/api/emotions")
def get_emotions():
    df = load_dataset()
    if "emotion" not in df.columns:
        return {"happy": 25, "angry": 25, "sad": 25, "neutral": 25}
    
    counts = df["emotion"].value_counts().to_dict()
    total = len(df)
    
    return {
        "happy": round((counts.get("happy", counts.get("joy", 0)) / total) * 100, 2) if total > 0 else 0,
        "angry": round((counts.get("angry", counts.get("anger", 0)) / total) * 100, 2) if total > 0 else 0,
        "sad": round((counts.get("sad", counts.get("sadness", 0)) / total) * 100, 2) if total > 0 else 0,
        "neutral": round((counts.get("neutral", 0) / total) * 100, 2) if total > 0 else 0
    }

@app.get("/api/hashtags")
def get_hashtags():
    df = load_dataset()
    if "hashtag" not in df.columns:
        return []
    
    top_hashtags = df["hashtag"].value_counts().head(10)
    return [{"hashtag": tag.replace("#", ""), "count": int(count)} for tag, count in top_hashtags.items()]

@app.get("/api/engagement")
def get_engagement():
    df = load_dataset()
    likes = int(df["likes"].sum()) if "likes" in df.columns else 0
    comments = int(df["comments"].sum()) if "comments" in df.columns else 0
    shares = int(df["shares"].sum()) if "shares" in df.columns else 0
    total_posts = len(df)
    avg_engagement = float(df["engagement_score"].mean()) if "engagement_score" in df.columns else 0.0

    return {
        "total_posts": total_posts,
        "likes": likes,
        "comments": comments,
        "shares": shares,
        "average_engagement": round(avg_engagement, 2)
    }


@app.get("/api/engagement/platforms")
def get_engagement_platforms():
    df = load_dataset()
    if "platform" not in df.columns:
        return []

    grouped = df.groupby("platform", dropna=True).agg(
        likes=("likes", "sum") if "likes" in df.columns else ("platform", "size"),
        comments=("comments", "sum") if "comments" in df.columns else ("platform", "size"),
        shares=("shares", "sum") if "shares" in df.columns else ("platform", "size"),
        engagement_score=("engagement_score", "mean") if "engagement_score" in df.columns else ("platform", "size")
    ).reset_index()

    results = []
    for _, row in grouped.iterrows():
        results.append({
            "name": row["platform"],
            "likes": int(row["likes"]) if pd.notna(row["likes"]) else 0,
            "comments": int(row["comments"]) if pd.notna(row["comments"]) else 0,
            "shares": int(row["shares"]) if pd.notna(row["shares"]) else 0,
            "score": round(float(row["engagement_score"]), 1) if pd.notna(row["engagement_score"]) else 0.0,
        })

    return sorted(results, key=lambda item: item["score"], reverse=True)

@app.post("/api/predict", response_model=PredictResponse)
def predict_sentiment(req: PredictRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Le texte ne peut pas être vide.")

    # Si le modèle est chargé
    if model is not None and vectorizer is not None:
        try:
            # Importation dynamique du preprocess_text pour éviter des dépendances NLTK manquantes au démarrage
            from preprocessing import preprocess_text
            cleaned_text = preprocess_text(req.text)
            if not cleaned_text:
                return {"sentiment": "neutral", "confidence": 0.5}

            features = vectorizer.transform([cleaned_text])
            pred_id = int(model.predict(features)[0])

            # Calculer la confiance (predict_proba ou decision_function)
            confidence = 0.90
            if hasattr(model, "predict_proba"):
                probs = model.predict_proba(features)[0]
                confidence = float(max(probs))
            elif hasattr(model, "decision_function"):
                dec = model.decision_function(features)[0]
                confidence = float(1 / (1 + np.exp(-abs(dec))))

            sentiment = "positive" if pred_id == 1 else "negative"
            return {"sentiment": sentiment, "confidence": round(confidence, 2)}
        except Exception as e:
            logger.error(f"Erreur prédiction modèle: {e}")
            res = predict_lexical(req.text)
            logger.warning("Fallback lexical : %s (conf=%.2f)", res["sentiment"], res["confidence"])
            return PredictResponse(sentiment=res["sentiment"], confidence=res["confidence"])
    else:
        res = predict_lexical(req.text)
        return PredictResponse(sentiment=res["sentiment"], confidence=res["confidence"])
