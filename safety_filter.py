"""
safety_filter.py
----------------
Safety and crisis detection utilities for EmotiCare AI.

This module detects potentially high-risk messages (e.g. self-harm intent)
and provides a templated, empathetic response that:
  - acknowledges the user's feelings
  - encourages reaching out to trusted people
  - gently suggests professional and emergency help
  - avoids pretending to be a therapist or giving diagnoses
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class SafetyCheckResult:
    """Represents the outcome of a safety / crisis check."""

    is_crisis: bool
    matched_phrase: Optional[str] = None


# Phrases and patterns that indicate potential crisis / self-harm intent.
CRISIS_PATTERNS = [
    r"\bi want to die\b",
    r"\bi wanna die\b",
    r"\bi want to end my life\b",
    r"\bend my life\b",
    r"\bno reason to live\b",
    r"\bi don['’]t want to live\b",
    r"\bkill myself\b",
    r"\bkill me\b",
    r"\bsuicide\b",
    r"\bcommit suicide\b",
    r"\bself[-\s]?harm\b",
]

CRISIS_REGEXES = [re.compile(pat, flags=re.IGNORECASE) for pat in CRISIS_PATTERNS]


def check_crisis(text: str) -> SafetyCheckResult:
    """
    Check if the given text appears to express self-harm or suicide intent.

    Parameters
    ----------
    text : str
        The user message.

    Returns
    -------
    SafetyCheckResult
        is_crisis: True if a crisis indicator is detected.
        matched_phrase: The phrase or pattern that triggered detection.
    """

    content = (text or "").strip()
    if not content:
        return SafetyCheckResult(is_crisis=False)

    for regex in CRISIS_REGEXES:
        match = regex.search(content)
        if match:
            return SafetyCheckResult(is_crisis=True, matched_phrase=match.group(0))

    return SafetyCheckResult(is_crisis=False)


def build_crisis_response(user_name: Optional[str] = None) -> str:
    """
    Construct an empathetic, non-clinical response for high‑risk messages.

    This response:
      - validates the user's feelings
      - recommends talking to trusted people
      - encourages contacting mental health professionals
      - clearly states this is not medical advice
      - suggests emergency services or crisis hotlines in urgent situations
    """

    name_fragment = f"{user_name}, " if user_name else ""

    return (
        f"{name_fragment}I'm really glad you shared this with me. It sounds like you're "
        "going through something incredibly heavy, and you don't deserve to carry it alone.\n\n"
        "I'm not a therapist or a medical professional, so I can't give medical advice, "
        "but you *do* deserve real, human support.\n\n"
        "- If you can, please reach out to someone you trust right now "
        "(a close friend, family member, mentor, or partner) and let them know how you're feeling.\n"
        "- It could really help to talk to a licensed mental health professional who is trained "
        "to support people through moments like this.\n"
        "- If you ever feel like you might act on these thoughts or are in immediate danger, "
        "please contact your local emergency services or a crisis hotline in your country right away.\n\n"
        "If you’d like, we can also talk a bit about what’s been weighing on you and take it one small step at a time."
    )


__all__ = ["SafetyCheckResult", "check_crisis", "build_crisis_response"]

