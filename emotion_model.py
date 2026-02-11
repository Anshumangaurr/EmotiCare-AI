"""
emotion_model.py
-----------------
Emotion detection utilities for EmotiCare AI.

Uses a pretrained HuggingFace model:
    j-hartmann/emotion-english-distilroberta-base

The main entry point is `detect_emotion(text)` which returns:
    - a mapping of canonical emotion names to scores
    - the primary (highest scoring) emotion under key "primary_emotion"
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict

from transformers import pipeline


# Map model-specific labels to canonical emotion names we want to use
LABEL_CANONICAL_MAP = {
    "joy": "happy",
    "sadness": "sad",
    "anger": "angry",
    "fear": "fear",
    "neutral": "neutral",
    "love": "love",
    "surprise": "surprise",
}

# Canonical keys we care about for downstream logic / UI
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
    """
    Lazily load and cache the HuggingFace emotion analysis pipeline.

    Using lru_cache ensures the relatively heavy model is only loaded once
    per process, which is important for Streamlit apps.
    """

    clf = pipeline(
        "text-classification",
        model="j-hartmann/emotion-english-distilroberta-base",
        return_all_scores=True,
    )
    return clf


def detect_emotion(text: str) -> Dict[str, float]:
    """
    Detect emotion scores from a piece of text.

    Parameters
    ----------
    text : str
        User input text.

    Returns
    -------
    Dict[str, float]
        A dictionary with:
          - keys for canonical emotions: happy, sad, angry, fear, neutral, love, surprise
          - float scores between 0 and 1
          - an additional key "primary_emotion" pointing to the highest-scoring emotion

    Example
    -------
    >>> detect_emotion("I feel really low and alone today")
    {
        "happy": 0.01,
        "sad": 0.75,
        "angry": 0.02,
        "fear": 0.1,
        "neutral": 0.03,
        "love": 0.01,
        "surprise": 0.08,
        "primary_emotion": "sad",
    }
    """

    text = (text or "").strip()
    if not text:
        # Empty input: fall back to neutral
        scores = {emotion: 0.0 for emotion in CANONICAL_EMOTIONS}
        scores["neutral"] = 1.0
        scores["primary_emotion"] = "neutral"
        return scores

    classifier = _get_emotion_pipeline()
    # HF pipeline returns list of list of scores when return_all_scores=True
    raw = classifier(text)[0]

    scores: Dict[str, float] = {emotion: 0.0 for emotion in CANONICAL_EMOTIONS}

    for item in raw:
        label = item.get("label", "").lower()
        score = float(item.get("score", 0.0))
        canonical = LABEL_CANONICAL_MAP.get(label)
        if canonical:
            scores[canonical] = score

    # Fallback: if all zeros (unexpected), default to neutral
    if all(v == 0.0 for v in scores.values()):
        scores["neutral"] = 1.0

    # Determine primary emotion
    primary = max(scores.items(), key=lambda kv: kv[1])[0]
    scores["primary_emotion"] = primary

    return scores


__all__ = ["detect_emotion", "CANONICAL_EMOTIONS"]

