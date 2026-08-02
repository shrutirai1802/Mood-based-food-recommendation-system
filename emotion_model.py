"""
emotion_model.py
-----------------
Module 2 (NLP Preprocessing) + Module 3 (Sentiment & Emotion Detection Engine).

Uses:
- VADER (vaderSentiment) for sentiment polarity (positive / negative / neutral + intensity)
- TF-IDF + Logistic Regression for fine-grained emotion classification
  (happy, sad, stressed, angry, bored, energetic, romantic, lonely)

The training data below is a small, hand-labeled seed dataset. In a real
production project you would replace/extend this with a proper dataset
(e.g. GoEmotions, ISEAR) — see the training_data list for the format to follow.
"""

import re
import string
import joblib
import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

MODEL_PATH = os.path.join(os.path.dirname(__file__), "emotion_pipeline.joblib")

# ---------------------------------------------------------------------------
# Module 2: NLP Preprocessing
# ---------------------------------------------------------------------------
def clean_text(text: str) -> str:
    """Lowercase, strip punctuation/extra whitespace. Keep words intact for TF-IDF."""
    text = text.lower().strip()
    text = re.sub(r"http\S+|www\S+", " ", text)          # remove URLs
    text = re.sub(r"[^a-z\s']", " ", text)                # keep letters/apostrophes
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ---------------------------------------------------------------------------
# Seed training data for the emotion classifier
# Format: (example_sentence, mood_label)
# ---------------------------------------------------------------------------
TRAINING_DATA = [
    # happy
    ("I am so happy today everything is going great", "happy"),
    ("Feeling fantastic and full of joy right now", "happy"),
    ("I just got great news and I am thrilled", "happy"),
    ("Life is wonderful, I feel amazing", "happy"),
    ("I am cheerful and excited about the day", "happy"),
    ("What a great day, I feel awesome", "happy"),
    ("I am grinning ear to ear, so delighted", "happy"),
    # sad
    ("I feel really down and sad today", "sad"),
    ("I am heartbroken and want to cry", "sad"),
    ("Everything feels gloomy and I am upset", "sad"),
    ("I feel low and depressed right now", "sad"),
    ("I am grieving and feel very sorrowful", "sad"),
    ("I just feel blue and miserable today", "sad"),
    ("Nothing feels right, I am so unhappy", "sad"),
    # stressed
    ("I have so many deadlines and I feel overwhelmed", "stressed"),
    ("I am anxious about my exam tomorrow", "stressed"),
    ("Work is piling up and I feel stressed out", "stressed"),
    ("I can't stop worrying about everything", "stressed"),
    ("I feel tense and under a lot of pressure", "stressed"),
    ("My mind is racing with worry and stress", "stressed"),
    ("I feel nervous and overwhelmed with tasks", "stressed"),
    # angry
    ("I am furious about what just happened", "angry"),
    ("This makes me so angry and irritated", "angry"),
    ("I am mad at my friend right now", "angry"),
    ("I feel enraged and frustrated", "angry"),
    ("I am annoyed and losing my patience", "angry"),
    ("I am so pissed off about this situation", "angry"),
    ("I feel like screaming, I am that angry", "angry"),
    # bored
    ("I have nothing to do and I am so bored", "bored"),
    ("This day feels dull and repetitive", "bored"),
    ("I am tired of doing the same thing every day", "bored"),
    ("Nothing interesting is happening, I am bored", "bored"),
    ("I feel restless and understimulated today", "bored"),
    ("I am yawning all day, so uneventful", "bored"),
    # energetic
    ("I feel pumped up and ready to conquer the day", "energetic"),
    ("I am full of energy after my workout", "energetic"),
    ("I feel active and motivated right now", "energetic"),
    ("I am ready to run a marathon, so much energy", "energetic"),
    ("I feel super active and productive today", "energetic"),
    ("I woke up feeling energized and strong", "energetic"),
    # romantic
    ("I am thinking about my partner and feeling loved", "romantic"),
    ("Tonight is a special date night, I feel romantic", "romantic"),
    ("I feel butterflies thinking about my crush", "romantic"),
    ("I am in a loving and affectionate mood", "romantic"),
    ("I feel warm and romantic tonight", "romantic"),
    # lonely
    ("I feel so alone and isolated right now", "lonely"),
    ("Nobody is around and I feel lonely", "lonely"),
    ("I miss having company, I feel isolated", "lonely"),
    ("I feel disconnected from everyone today", "lonely"),
    ("I am by myself and feeling quite lonely", "lonely"),
]


def _train_pipeline():
    texts = [clean_text(t) for t, _ in TRAINING_DATA]
    labels = [label for _, label in TRAINING_DATA]

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    pipeline.fit(texts, labels)
    joblib.dump(pipeline, MODEL_PATH)
    return pipeline


def load_or_train_pipeline():
    if os.path.exists(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception:
            pass
    return _train_pipeline()


# Train once at import time (fast: tiny dataset)
_pipeline = load_or_train_pipeline()
_vader = SentimentIntensityAnalyzer()


# ---------------------------------------------------------------------------
# Module 3: Sentiment & Emotion Detection Engine
# ---------------------------------------------------------------------------
def get_sentiment(text: str) -> dict:
    """Return VADER polarity scores: neg, neu, pos, compound."""
    return _vader.polarity_scores(text)


def predict_emotion(text: str) -> dict:
    """
    Predict fine-grained emotion/mood from free text.
    Returns: {"mood": str, "confidence": float, "all_scores": dict, "sentiment": dict}
    """
    cleaned = clean_text(text)
    if not cleaned:
        return {"mood": "neutral", "confidence": 0.0, "all_scores": {}, "sentiment": {}}

    probs = _pipeline.predict_proba([cleaned])[0]
    classes = _pipeline.classes_
    scores = dict(zip(classes, probs))
    best_mood = max(scores, key=scores.get)
    confidence = scores[best_mood]

    sentiment = get_sentiment(text)

    return {
        "mood": best_mood,
        "confidence": round(float(confidence), 3),
        "all_scores": {k: round(float(v), 3) for k, v in scores.items()},
        "sentiment": sentiment,
    }


if __name__ == "__main__":
    # Quick manual test
    samples = [
        "I feel so stressed about my upcoming exams",
        "I am super happy and excited today!",
        "I feel really lonely tonight",
        "I am furious, this is so unfair",
    ]
    for s in samples:
        print(s, "->", predict_emotion(s))
