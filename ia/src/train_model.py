"""
train_model.py
==============
Entraînement et comparaison de modèles de Machine Learning pour l'analyse des sentiments.

Modèles entraînés :
- Logistic Regression
- Naive Bayes (Multinomial)
- Random Forest
- SVM (Support Vector Machine)

Métriques d'évaluation :
- Accuracy, Precision, Recall, F1-score
- Matrice de confusion

Le meilleur modèle est sauvegardé dans : ia/models/sentiment_model.pkl
"""

import os
import sys
import time
import logging
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix
)

# Ajouter le chemin du module src
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from preprocessing import preprocess_dataframe, fit_transform_tfidf, transform_tfidf

warnings.filterwarnings('ignore')

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('ia/training.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# =====================================================================
# CONFIGURATION
# =====================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'raw', 'sentiment140.csv')
MODEL_PATH = os.path.join(BASE_DIR, 'ia', 'models', 'sentiment_model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'ia', 'models', 'tfidf_vectorizer.pkl')
REPORTS_DIR = os.path.join(BASE_DIR, 'ia', 'models')

SAMPLE_SIZE = 100_000      # Taille de l'échantillon (sur 1.6M total)
TEST_SIZE = 0.2            # 20% pour le test
RANDOM_STATE = 42
MAX_TFIDF_FEATURES = 10_000


# =====================================================================
# CHARGEMENT DES DONNÉES
# =====================================================================
def load_sentiment140(filepath: str, sample_size: int = SAMPLE_SIZE) -> pd.DataFrame:
    """
    Charge le dataset Sentiment140.

    Colonnes : target, id, date, flag, user, text
    Labels : 0 = négatif, 4 = positif → converti en 0/1

    Args:
        filepath: Chemin vers sentiment140.csv
        sample_size: Nombre de lignes à échantillonner.

    Returns:
        DataFrame avec colonnes 'text' et 'sentiment'.
    """
    logger.info(f"📂 Chargement de {filepath}...")
    cols = ['target', 'id', 'date', 'flag', 'user', 'text']

    df = pd.read_csv(
        filepath,
        encoding='latin-1',
        header=None,
        names=cols,
        usecols=['target', 'text']
    )

    logger.info(f"📊 Dataset chargé : {len(df):,} lignes")

    # Convertir les labels : 0 → 0 (négatif), 4 → 1 (positif)
    df['sentiment'] = df['target'].map({0: 0, 4: 1})
    df = df[['text', 'sentiment']].dropna()

    # Équilibrer les classes
    neg = df[df['sentiment'] == 0]
    pos = df[df['sentiment'] == 1]
    n = min(len(neg), len(pos), sample_size // 2)

    df_sampled = pd.concat([
        neg.sample(n, random_state=RANDOM_STATE),
        pos.sample(n, random_state=RANDOM_STATE)
    ]).sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)

    logger.info(f"✅ Échantillon : {len(df_sampled):,} lignes (équilibré : {n:,} négatif / {n:,} positif)")
    return df_sampled


# =====================================================================
# MODÈLES
# =====================================================================
def get_models() -> dict:
    """
    Retourne un dictionnaire des modèles à entraîner.

    Returns:
        Dict {nom: instance_modèle}
    """
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            C=1.0,
            solver='lbfgs',
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        "Naive Bayes": MultinomialNB(alpha=0.1),
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        "SVM (LinearSVC)": LinearSVC(
            C=1.0,
            max_iter=2000,
            random_state=RANDOM_STATE
        )
    }


# =====================================================================
# ÉVALUATION
# =====================================================================
def evaluate_model(model, X_test, y_test, model_name: str) -> dict:
    """
    Évalue un modèle et retourne ses métriques.

    Args:
        model: Modèle entraîné.
        X_test: Features de test.
        y_test: Labels de test.
        model_name: Nom du modèle.

    Returns:
        Dict des métriques.
    """
    y_pred = model.predict(X_test)

    metrics = {
        'Model': model_name,
        'Accuracy': accuracy_score(y_test, y_pred),
        'Precision': precision_score(y_test, y_pred, average='weighted', zero_division=0),
        'Recall': recall_score(y_test, y_pred, average='weighted', zero_division=0),
        'F1-Score': f1_score(y_test, y_pred, average='weighted', zero_division=0),
    }

    logger.info(f"\n📊 {model_name}")
    logger.info(f"   Accuracy  : {metrics['Accuracy']:.4f}")
    logger.info(f"   Precision : {metrics['Precision']:.4f}")
    logger.info(f"   Recall    : {metrics['Recall']:.4f}")
    logger.info(f"   F1-Score  : {metrics['F1-Score']:.4f}")
    logger.info(f"\n{classification_report(y_test, y_pred, target_names=['Négatif', 'Positif'])}")

    return metrics, y_pred


def plot_confusion_matrix(y_test, y_pred, model_name: str, save_dir: str):
    """Génère et sauvegarde la matrice de confusion."""
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Négatif', 'Positif'],
                yticklabels=['Négatif', 'Positif'], ax=ax)
    ax.set_title(f'Matrice de Confusion\n{model_name}', fontsize=14, fontweight='bold')
    ax.set_ylabel('Réel', fontsize=12)
    ax.set_xlabel('Prédit', fontsize=12)
    plt.tight_layout()

    filename = model_name.replace(' ', '_').replace('(', '').replace(')', '').lower()
    filepath = os.path.join(save_dir, f'confusion_matrix_{filename}.png')
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    logger.info(f"💾 Matrice sauvegardée : {filepath}")


def plot_comparison(results_df: pd.DataFrame, save_dir: str):
    """Génère un graphique comparatif des modèles."""
    metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Comparaison des Modèles — Analyse des Sentiments', fontsize=16, fontweight='bold')

    colors = ['#4C9BE8', '#E85C45', '#2ECC71', '#F39C12']

    for idx, (metric, ax) in enumerate(zip(metrics, axes.flatten())):
        bars = ax.bar(results_df['Model'], results_df[metric],
                      color=colors, edgecolor='white', linewidth=1.5, alpha=0.9)
        ax.set_title(metric, fontsize=13, fontweight='bold')
        ax.set_ylim(0, 1.05)
        ax.set_ylabel('Score', fontsize=11)
        ax.tick_params(axis='x', rotation=25)

        for bar, val in zip(bars, results_df[metric]):
            ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.01,
                    f'{val:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_facecolor('#f8f9fa')
        ax.grid(axis='y', linestyle='--', alpha=0.5)

    plt.tight_layout()
    filepath = os.path.join(save_dir, 'models_comparison.png')
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    logger.info(f"💾 Graphique comparatif sauvegardé : {filepath}")


# =====================================================================
# PIPELINE PRINCIPAL
# =====================================================================
def main():
    logger.info("=" * 70)
    logger.info("🚀 DÉMARRAGE DE L'ENTRAÎNEMENT — ANALYSE DES SENTIMENTS")
    logger.info("=" * 70)
    start_total = time.time()

    # --- 1. Chargement ---
    df = load_sentiment140(DATA_PATH, sample_size=SAMPLE_SIZE)

    # --- 2. Prétraitement ---
    logger.info("\n🔄 Prétraitement NLP en cours...")
    df = preprocess_dataframe(df, text_column='text', use_lemmatization=True)
    logger.info(f"✅ Prétraitement terminé. {len(df):,} textes valides.")

    # --- 3. Split train/test ---
    X = df['text_clean']
    y = df['sentiment']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    logger.info(f"\n📊 Train : {len(X_train):,} | Test : {len(X_test):,}")

    # --- 4. TF-IDF ---
    logger.info("\n🔄 Vectorisation TF-IDF...")
    X_train_tfidf, vectorizer = fit_transform_tfidf(X_train, max_features=MAX_TFIDF_FEATURES)
    X_test_tfidf = transform_tfidf(X_test, vectorizer)

    # --- 5. Entraînement & Évaluation ---
    models = get_models()
    all_results = []
    trained_models = {}

    logger.info("\n" + "=" * 70)
    logger.info("🏋️  ENTRAÎNEMENT DES MODÈLES")
    logger.info("=" * 70)

    for name, model in models.items():
        logger.info(f"\n⚙️  Entraînement : {name}...")
        t0 = time.time()
        model.fit(X_train_tfidf, y_train)
        elapsed = time.time() - t0
        logger.info(f"⏱️  Durée : {elapsed:.1f}s")

        metrics, y_pred = evaluate_model(model, X_test_tfidf, y_test, name)
        all_results.append(metrics)
        trained_models[name] = model

        # Matrice de confusion
        plot_confusion_matrix(y_test, y_pred, name, REPORTS_DIR)

    # --- 6. Tableau comparatif ---
    results_df = pd.DataFrame(all_results).sort_values('F1-Score', ascending=False)

    logger.info("\n" + "=" * 70)
    logger.info("📊 RÉSULTATS FINAUX")
    logger.info("=" * 70)
    logger.info("\n" + results_df.to_string(index=False))

    # Graphique comparatif
    plot_comparison(results_df, REPORTS_DIR)

    # Sauvegarder le tableau CSV
    results_df.to_csv(os.path.join(REPORTS_DIR, 'model_results.csv'), index=False)

    # --- 7. Sauvegarder le meilleur modèle ---
    best_model_name = results_df.iloc[0]['Model']
    best_model = trained_models[best_model_name]
    best_f1 = results_df.iloc[0]['F1-Score']

    logger.info(f"\n🏆 Meilleur modèle : {best_model_name} (F1 = {best_f1:.4f})")

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)

    logger.info(f"💾 Modèle sauvegardé  : {MODEL_PATH}")
    logger.info(f"💾 Vectoriseur sauvegardé : {VECTORIZER_PATH}")

    total_time = time.time() - start_total
    logger.info(f"\n✅ Pipeline terminé en {total_time/60:.1f} minutes.")
    logger.info("=" * 70)

    return best_model, vectorizer, results_df


if __name__ == "__main__":
    main()
