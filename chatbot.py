"""
chatbot.py
----------
Core conversational logic for EmotiCare AI.

This module wires together:
  - safety filtering for crisis / self-harm content
  - emotion detection for each user message
  - dynamic system prompt construction
  - OpenAI GPT-based response generation
  - session memory (conversation + emotional trend)

The actual Streamlit UI is implemented in `app.py`.
"""

from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple

from openai import OpenAI

from emotion_model import detect_emotion
from memory import (
    add_message,
    get_conversation_history,
    get_emotional_trend_summary,
    init_session_state,
    record_user_emotion,
    should_acknowledge_long_sadness,
)
from prompts import build_system_prompt
from safety_filter import SafetyCheckResult, build_crisis_response, check_crisis


# Default OpenAI model and generation settings.
DEFAULT_MODEL = os.getenv("EMOTICARE_MODEL", "gpt-4o-mini")
DEFAULT_TEMPERATURE = float(os.getenv("EMOTICARE_TEMPERATURE", "0.7"))


def _get_openai_client() -> OpenAI:
    """
    Create an OpenAI client. Relies on the OPENAI_API_KEY environment variable
    being set, which is typical for local development and deployment.
    """

    # The OpenAI Python SDK automatically reads OPENAI_API_KEY from the
    # environment if not explicitly passed, but we make it explicit for clarity.
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY environment variable is not set. "
            "Set it before running EmotiCare AI."
        )
    return OpenAI(api_key=api_key)


def handle_user_message(
    user_message: str,
    session_state: Dict[str, Any],
) -> Tuple[str, Optional[str], bool]:
    """
    High-level entry point used by the Streamlit app.

    Parameters
    ----------
    user_message : str
        The incoming user message from the chat UI.
    session_state : dict-like
        Streamlit session state or similar.

    Returns
    -------
    Tuple[str, Optional[str], bool]
        - assistant_reply: text reply to display
        - detected_primary_emotion: primary emotion label for this user message
        - used_safety_response: True if a crisis-safe template was used instead of LLM
    """

    init_session_state(session_state)

    # 1) Safety / crisis detection
    safety_result: SafetyCheckResult = check_crisis(user_message)
    if safety_result.is_crisis:
        crisis_reply = build_crisis_response(session_state.get("user_name"))
        # Record the user message (tagged as 'crisis') and the assistant's crisis reply.
        add_message(session_state, "user", user_message, emotion="crisis")
        add_message(session_state, "assistant", crisis_reply)
        return crisis_reply, "crisis", True

    # 2) Emotion detection for this specific user message
    emotion_scores = detect_emotion(user_message)
    primary_emotion = emotion_scores.get("primary_emotion")
    record_user_emotion(session_state, primary_emotion or "neutral")

    # 3) Append user message to memory
    add_message(session_state, "user", user_message, emotion=primary_emotion)

    # 4) Build dynamic system prompt
    emotional_trend_summary = get_emotional_trend_summary(session_state)
    system_prompt = build_system_prompt(
        user_name=session_state.get("user_name"),
        initial_emotion=session_state.get("initial_emotion"),
        current_emotion=primary_emotion,
        emotional_trend_summary=emotional_trend_summary,
    )

    # 5) Prepare messages for the LLM (system + recent history)
    history = get_conversation_history(session_state, limit=20)
    messages_for_llm = [{"role": "system", "content": system_prompt}]
    for raw_msg in history:
        if not isinstance(raw_msg, dict):
            # Skip any unexpected legacy values
            continue
        msg = raw_msg
        role = msg.get("role")
        content = msg.get("content")
        if not role or not content:
            continue
        # Streamlit memory uses 'assistant' and 'user', which matches OpenAI roles.
        messages_for_llm.append({"role": role, "content": content})

    # 6) Call OpenAI to generate a supportive reply
    client = _get_openai_client()
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        temperature=DEFAULT_TEMPERATURE,
        messages=messages_for_llm,
    )
    assistant_reply = response.choices[0].message.content or ""

    # 7) Optionally deepen acknowledgment for long-term sadness / distress
    if should_acknowledge_long_sadness(session_state):
        extra = (
            "\n\nI also want to acknowledge that you've been feeling low for a while now. "
            "If you feel comfortable, we can gently explore what's been weighing on you most, "
            "or we can just sit with how you're feeling together for a bit."
        )
        assistant_reply += extra

    # 8) Save assistant reply into memory
    add_message(session_state, "assistant", assistant_reply)

    return assistant_reply, primary_emotion, False


__all__ = ["handle_user_message", "DEFAULT_MODEL", "DEFAULT_TEMPERATURE"]

