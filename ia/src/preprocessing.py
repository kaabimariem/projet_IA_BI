"""
preprocessing.py
================
Module de prétraitement NLP pour l'analyse des sentiments.

Fonctionnalités :
- Nettoyage du texte (URLs, mentions, HTML, caractères spéciaux)
- Tokenisation
- Suppression des stop words
- Stemming (SnowballStemmer)
- Lemmatisation (WordNetLemmatizer)
- Vectorisation TF-IDF
"""

import re
import string
import logging
import numpy as np
import pandas as pd
import nltk

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import SnowballStemmer, WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def download_nltk_resources():
    """Télécharge les ressources NLTK nécessaires."""
    resources = ['stopwords', 'punkt', 'wordnet', 'omw-1.4', 'punkt_tab']
    for resource in resources:
        try:
            nltk.download(resource, quiet=True)
        except Exception as e:
            logger.warning(f"Impossible de télécharger {resource}: {e}")
    logger.info("✅ Ressources NLTK téléchargées")


# Initialisation des outils NLP
download_nltk_resources()
stemmer = SnowballStemmer("english")
lemmatizer = WordNetLemmatizer()
STOP_WORDS = set(stopwords.words('english'))


def clean_text(text: str) -> str:
    """
    Nettoie un texte brut en supprimant :
    - URLs
    - Mentions (@user)
    - Hashtags (#tag → mot conservé sans #)
    - Balises HTML
    - Caractères spéciaux et ponctuation
    - Chiffres
    - Espaces multiples

    Args:
        text: Texte brut à nettoyer.

    Returns:
        Texte nettoyé en minuscules.
    """
    if not isinstance(text, str):
        return ""

    # Supprimer les URLs
    text = re.sub(r'http\S+|www\.\S+', '', text)

    # Supprimer les mentions (@utilisateur)
    text = re.sub(r'@\w+', '', text)

    # Conserver le mot du hashtag sans le #
    text = re.sub(r'#(\w+)', r'\1', text)

    # Supprimer les balises HTML
    text = re.sub(r'<.*?>', '', text)

    # Supprimer la ponctuation et les chiffres
    text = re.sub(r'[^a-zA-Z\s]', '', text)

    # Convertir en minuscules
    text = text.lower()

    # Supprimer les espaces multiples
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def tokenize(text: str) -> list:
    """
    Tokenise un texte nettoyé.

    Args:
        text: Texte nettoyé.

    Returns:
        Liste de tokens.
    """
    return word_tokenize(text)


def remove_stopwords(tokens: list) -> list:
    """
    Supprime les stop words d'une liste de tokens.

    Args:
        tokens: Liste de tokens.

    Returns:
        Liste de tokens sans stop words.
    """
    return [token for token in tokens if token not in STOP_WORDS and len(token) > 2]


def apply_stemming(tokens: list) -> list:
    """
    Applique le stemming (SnowballStemmer) sur une liste de tokens.

    Args:
        tokens: Liste de tokens.

    Returns:
        Liste de tokens après stemming.
    """
    return [stemmer.stem(token) for token in tokens]


def apply_lemmatization(tokens: list) -> list:
    """
    Applique la lemmatisation (WordNetLemmatizer) sur une liste de tokens.

    Args:
        tokens: Liste de tokens.

    Returns:
        Liste de tokens après lemmatisation.
    """
    return [lemmatizer.lemmatize(token) for token in tokens]


def preprocess_text(text: str, use_stemming: bool = False, use_lemmatization: bool = True) -> str:
    """
    Pipeline complet de prétraitement NLP.

    Étapes :
    1. Nettoyage du texte
    2. Tokenisation
    3. Suppression des stop words
    4. Stemming ou Lemmatisation

    Args:
        text: Texte brut.
        use_stemming: Appliquer le stemming (défaut: False).
        use_lemmatization: Appliquer la lemmatisation (défaut: True).

    Returns:
        Texte prétraité sous forme de chaîne.
    """
    text = clean_text(text)
    tokens = tokenize(text)
    tokens = remove_stopwords(tokens)

    if use_stemming:
        tokens = apply_stemming(tokens)
    elif use_lemmatization:
        tokens = apply_lemmatization(tokens)

    return ' '.join(tokens)


def preprocess_dataframe(df: pd.DataFrame, text_column: str = 'text',
                          use_stemming: bool = False,
                          use_lemmatization: bool = True) -> pd.DataFrame:
    """
    Applique le pipeline de prétraitement sur une colonne texte d'un DataFrame.

    Args:
        df: DataFrame pandas.
        text_column: Nom de la colonne texte.
        use_stemming: Appliquer le stemming.
        use_lemmatization: Appliquer la lemmatisation.

    Returns:
        DataFrame avec une colonne 'text_clean' ajoutée.
    """
    logger.info(f"🔄 Prétraitement de {len(df)} textes...")
    df = df.copy()
    df['text_clean'] = df[text_column].apply(
        lambda x: preprocess_text(x, use_stemming, use_lemmatization)
    )
    # Supprimer les textes vides après nettoyage
    initial_len = len(df)
    df = df[df['text_clean'].str.len() > 0].reset_index(drop=True)
    logger.info(f"✅ Prétraitement terminé. {initial_len - len(df)} textes vides supprimés.")
    return df


def create_tfidf_vectorizer(max_features: int = 10000, ngram_range: tuple = (1, 2)) -> TfidfVectorizer:
    """
    Crée un vectoriseur TF-IDF.

    Args:
        max_features: Nombre maximum de features.
        ngram_range: Plage de n-grammes (min, max).

    Returns:
        Instance de TfidfVectorizer.
    """
    return TfidfVectorizer(
        max_features=max_features,
        ngram_range=ngram_range,
        min_df=2,
        max_df=0.95,
        sublinear_tf=True
    )


def fit_transform_tfidf(texts: pd.Series, max_features: int = 10000) -> tuple:
    """
    Ajuste et transforme les textes en matrice TF-IDF.

    Args:
        texts: Série pandas de textes prétraités.
        max_features: Nombre maximum de features.

    Returns:
        Tuple (matrice TF-IDF, vectoriseur ajusté).
    """
    vectorizer = create_tfidf_vectorizer(max_features=max_features)
    X = vectorizer.fit_transform(texts)
    logger.info(f"✅ TF-IDF ajusté : {X.shape[0]} documents, {X.shape[1]} features")
    return X, vectorizer


def transform_tfidf(texts: pd.Series, vectorizer: TfidfVectorizer):
    """
    Transforme des textes en matrice TF-IDF avec un vectoriseur déjà ajusté.

    Args:
        texts: Série pandas de textes prétraités.
        vectorizer: Vectoriseur TF-IDF déjà ajusté.

    Returns:
        Matrice TF-IDF.
    """
    return vectorizer.transform(texts)


if __name__ == "__main__":
    # Test rapide du module
    exemples = [
        "I love this product! It's amazing!! 😍 #happy @user123",
        "This is the worst experience ever. I hate it! http://example.com",
        "Feeling neutral about this. Not good, not bad.",
    ]

    print("\n=== Test du pipeline de prétraitement ===\n")
    for texte in exemples:
        resultat = preprocess_text(texte)
        print(f"Original  : {texte}")
        print(f"Nettoyé   : {resultat}")
        print("-" * 60)
