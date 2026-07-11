"""
prediction.py
=============
Script de prédiction de sentiment pour de nouvelles publications.

Utilisation :
    # Mode interactif (CLI)
    python ia/src/prediction.py

    # Mode script
    from ia.src.prediction import SentimentPredictor
    predictor = SentimentPredictor()
    result = predictor.predict("I love this product!")
    print(result)

Le modèle doit avoir été entraîné préalablement avec train_model.py.
"""

import os
import sys
import logging
import joblib
import pandas as pd
import numpy as np

# Ajouter le chemin du module src
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from preprocessing import preprocess_text, transform_tfidf

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# =====================================================================
# CONFIGURATION DES CHEMINS
# =====================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, 'ia', 'models', 'sentiment_model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'ia', 'models', 'tfidf_vectorizer.pkl')

# Mapping des labels
SENTIMENT_LABELS = {0: 'Négatif', 1: 'Positif'}
SENTIMENT_EMOJIS = {0: '😞', 1: '😊'}
SENTIMENT_COLORS = {0: '🔴', 1: '🟢'}


class SentimentPredictor:
    """
    Classe pour prédire le sentiment d'une publication.

    Exemple :
        predictor = SentimentPredictor()
        result = predictor.predict("This is amazing!")
        print(result['sentiment_label'])  # → Positif
    """

    def __init__(self, model_path: str = MODEL_PATH, vectorizer_path: str = VECTORIZER_PATH):
        """
        Charge le modèle et le vectoriseur depuis le disque.

        Args:
            model_path: Chemin vers le modèle .pkl
            vectorizer_path: Chemin vers le vectoriseur TF-IDF .pkl
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"❌ Modèle non trouvé : {model_path}\n"
                "Veuillez d'abord exécuter : python ia/src/train_model.py"
            )
        if not os.path.exists(vectorizer_path):
            raise FileNotFoundError(
                f"❌ Vectoriseur non trouvé : {vectorizer_path}\n"
                "Veuillez d'abord exécuter : python ia/src/train_model.py"
            )

        self.model = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)
        logger.info(f"✅ Modèle chargé : {type(self.model).__name__}")

    def predict(self, text: str) -> dict:
        """
        Prédit le sentiment d'un texte unique.

        Args:
            text: Publication texte à analyser.

        Returns:
            Dict avec :
                - original_text: Texte original
                - cleaned_text: Texte après nettoyage
                - sentiment_id: 0 (négatif) ou 1 (positif)
                - sentiment_label: 'Négatif' ou 'Positif'
                - confidence: Score de confiance (si disponible)
        """
        # Prétraitement
        cleaned = preprocess_text(text)

        if not cleaned:
            return {
                'original_text': text,
                'cleaned_text': '',
                'sentiment_id': None,
                'sentiment_label': 'Indéterminé',
                'confidence': None,
                'emoji': '❓',
                'color': '⚪'
            }

        # Vectorisation
        X = transform_tfidf(pd.Series([cleaned]), self.vectorizer)

        # Prédiction
        sentiment_id = int(self.model.predict(X)[0])

        # Confiance (si le modèle supporte predict_proba)
        confidence = None
        if hasattr(self.model, 'predict_proba'):
            proba = self.model.predict_proba(X)[0]
            confidence = float(max(proba))
        elif hasattr(self.model, 'decision_function'):
            decision = self.model.decision_function(X)[0]
            # Normaliser le score de décision en confiance approximative
            confidence = float(1 / (1 + np.exp(-abs(decision))))

        return {
            'original_text': text,
            'cleaned_text': cleaned,
            'sentiment_id': sentiment_id,
            'sentiment_label': SENTIMENT_LABELS[sentiment_id],
            'confidence': confidence,
            'emoji': SENTIMENT_EMOJIS[sentiment_id],
            'color': SENTIMENT_COLORS[sentiment_id]
        }

    def predict_batch(self, texts: list) -> pd.DataFrame:
        """
        Prédit le sentiment pour une liste de textes.

        Args:
            texts: Liste de textes à analyser.

        Returns:
            DataFrame avec les prédictions.
        """
        results = [self.predict(text) for text in texts]
        return pd.DataFrame(results)

    def predict_from_csv(self, csv_path: str, text_column: str = 'text',
                          output_path: str = None) -> pd.DataFrame:
        """
        Prédit le sentiment pour toutes les lignes d'un fichier CSV.

        Args:
            csv_path: Chemin vers le CSV.
            text_column: Nom de la colonne texte.
            output_path: Chemin de sortie (optionnel).

        Returns:
            DataFrame avec les prédictions ajoutées.
        """
        logger.info(f"📂 Chargement : {csv_path}")
        df = pd.read_csv(csv_path)

        logger.info(f"🔄 Prédiction de {len(df):,} textes...")
        predictions = self.predict_batch(df[text_column].tolist())

        df['sentiment_prediction'] = predictions['sentiment_label'].values
        df['sentiment_id'] = predictions['sentiment_id'].values
        df['confidence'] = predictions['confidence'].values

        if output_path:
            df.to_csv(output_path, index=False)
            logger.info(f"💾 Résultats sauvegardés : {output_path}")

        return df


# =====================================================================
# INTERFACE CLI INTERACTIVE
# =====================================================================
def display_result(result: dict):
    """Affiche un résultat de prédiction de façon formatée."""
    print("\n" + "─" * 60)
    print(f"  📝 Texte    : {result['original_text'][:80]}")
    print(f"  🔧 Nettoyé  : {result['cleaned_text'][:80]}")
    print(f"  {result['color']} Sentiment : {result['emoji']} {result['sentiment_label']}")
    if result['confidence']:
        print(f"  📊 Confiance : {result['confidence']*100:.1f}%")
    print("─" * 60)


def interactive_mode(predictor: SentimentPredictor):
    """Mode interactif CLI pour tester des textes en temps réel."""
    print("\n" + "=" * 60)
    print("  🤖 ANALYSEUR DE SENTIMENTS — Mode Interactif")
    print("=" * 60)
    print("  Tapez une publication pour analyser son sentiment.")
    print("  Commandes : 'quit' pour quitter | 'demo' pour un exemple")
    print("=" * 60)

    demo_texts = [
        "I absolutely love this new feature! It's so intuitive and helpful 😍 #innovation",
        "This product is terrible. Worst purchase ever. Completely disappointed.",
        "Just got my order. It's okay, nothing special honestly.",
        "Breaking news! New AI breakthrough could change everything! #AI #tech",
        "Feeling grateful for all the support from the community today 🙏"
    ]

    while True:
        try:
            user_input = input("\n  📝 Entrez un texte > ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n  👋 Au revoir !\n")
                break

            if user_input.lower() == 'demo':
                print("\n  🎯 Mode démonstration :\n")
                for text in demo_texts:
                    result = predictor.predict(text)
                    display_result(result)
                continue

            result = predictor.predict(user_input)
            display_result(result)

        except KeyboardInterrupt:
            print("\n\n  👋 Au revoir !\n")
            break


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description='Prédiction de sentiment pour des publications réseaux sociaux'
    )
    parser.add_argument('--text', type=str, help='Texte à analyser directement')
    parser.add_argument('--csv', type=str, help='Chemin vers un CSV à analyser')
    parser.add_argument('--col', type=str, default='text', help='Colonne texte dans le CSV')
    parser.add_argument('--output', type=str, help='Chemin de sortie pour les résultats CSV')
    args = parser.parse_args()

    try:
        predictor = SentimentPredictor()

        if args.text:
            # Mode texte unique
            result = predictor.predict(args.text)
            display_result(result)

        elif args.csv:
            # Mode fichier CSV
            df_results = predictor.predict_from_csv(args.csv, args.col, args.output)
            print(df_results[['text' if args.col == 'text' else args.col,
                               'sentiment_prediction', 'confidence']].head(20).to_string())

        else:
            # Mode interactif
            interactive_mode(predictor)

    except FileNotFoundError as e:
        print(f"\n{e}\n")
        sys.exit(1)
