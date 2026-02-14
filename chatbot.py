from __future__ import annotations
from typing import Any, Dict, Optional, Tuple
import requests

from emotion_model import detect_emotion
from memory import (
    add_message,
    get_emotional_trend_summary,
    init_session_state,
    record_user_emotion,
    should_acknowledge_long_sadness,
)
from prompts import build_system_prompt
from safety_filter import SafetyCheckResult, build_crisis_response, check_crisis


# ============================================
# 🔥 OLLAMA LOCAL AI (SMART BRAIN)
# ============================================
def ask_local_llm(prompt: str) -> str:
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "phi",
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )

        if response.status_code == 200:
            return response.json()["response"].strip()

        return "I'm here with you. Tell me more."

    except Exception as e:
        print("LLM error:", e)
        return "I'm here with you. Something feels heavy, want to share more?"


# ============================================
# 🚀 MAIN MESSAGE HANDLER
# ============================================
def handle_user_message(
    user_message: str,
    session_state: Dict[str, Any],
) -> Tuple[str, Optional[str], bool]:

    init_session_state(session_state)

    # ============================
    # 1️⃣ CRISIS CHECK
    # ============================
    safety_result: SafetyCheckResult = check_crisis(user_message)

    if safety_result.is_crisis:
        crisis_reply = build_crisis_response(session_state.get("user_name"))

        add_message(session_state, "user", user_message, emotion="crisis")
        add_message(session_state, "assistant", crisis_reply)

        return crisis_reply, "crisis", True

    # ============================
    # 2️⃣ EMOTION DETECTION
    # ============================
    emotion_scores = detect_emotion(user_message)
    primary_emotion = emotion_scores.get("primary_emotion", "neutral")
    record_user_emotion(session_state, primary_emotion)

    # save user msg
    add_message(session_state, "user", user_message, emotion=primary_emotion)

    # ============================
    # 3️⃣ BUILD INTELLIGENT PROMPT
    # ============================
    emotional_trend_summary = get_emotional_trend_summary(session_state)

    system_prompt = build_system_prompt(
        user_name=session_state.get("user_name"),
        initial_emotion=session_state.get("initial_emotion"),
        current_emotion=primary_emotion,
        emotional_trend_summary=emotional_trend_summary,
    )

    full_prompt = f"""
You are EmotiCare, a warm, emotionally intelligent AI companion.

Speak like a caring human friend.
Be emotionally supportive, deep, and relevant.
Never give robotic or random answers.
Keep responses 3-6 lines.

{system_prompt}

User message: {user_message}
EmotiCare:
"""

    # ============================
    # 4️⃣ ASK LOCAL AI (PHI)
    # ============================
    assistant_reply = ask_local_llm(full_prompt)

    # ============================
    # 5️⃣ LONG SADNESS MEMORY
    # ============================
    if should_acknowledge_long_sadness(session_state):
        assistant_reply += (
            "\n\nI can sense this has been weighing on you for a while. "
            "You don't have to carry it alone."
        )

    # save reply
    add_message(session_state, "assistant", assistant_reply)

    return assistant_reply, primary_emotion, False
