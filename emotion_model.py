"""
emotion_model.py
Emotion detection for EmotiCare AI (FIXED VERSION)
"""

from __future__ import annotations
from functools import lru_cache
from typing import Dict
from transformers import pipeline

# Map model labels → our system labels
LABEL_CANONICAL_MAP = {
    "joy": "happy",
    "sadness": "sad",
    "anger": "angry",
    "fear": "fear",
    "neutral": "neutral",
    "love": "love",
    "surprise": "surprise",
}

CANONICAL_EMOTIONS = [
    "happy",
    "sad",
    "angry",
    "fear",
    "neutral",
    "love",
    "surprise",
]

@lru_cache(maxsize=1)
def _get_emotion_pipeline():
    clf = pipeline(
        "text-classification",
        model="j-hartmann/emotion-english-distilroberta-base",
        top_k=None
    )
    return clf

def detect_emotion(text: str) -> Dict[str, float]:

    text = (text or "").strip()
    if not text:
        scores = {emotion: 0.0 for emotion in CANONICAL_EMOTIONS}
        scores["neutral"] = 1.0
        scores["primary_emotion"] = "neutral"
        return scores

    classifier = _get_emotion_pipeline()
    result = classifier(text)

    # 🔥 handle all possible HF output formats safely
    raw = []
    if isinstance(result, list) and len(result) > 0:
        if isinstance(result[0], list):
            raw = result[0]
        elif isinstance(result[0], dict):
            raw = result

    scores: Dict[str, float] = {emotion: 0.0 for emotion in CANONICAL_EMOTIONS}

    for item in raw:
        try:
            label = str(item.get("label", "")).lower()
            score = float(item.get("score", 0.0))
            canonical = LABEL_CANONICAL_MAP.get(label)
            if canonical:
                scores[canonical] = score
        except:
            continue

    # fallback if model weird
    if all(v == 0.0 for v in scores.values()):
        scores["neutral"] = 1.0

    primary = max(scores.items(), key=lambda kv: kv[1])[0]
    scores["primary_emotion"] = primary

    return scores

__all__ = ["detect_emotion", "CANONICAL_EMOTIONS"]
