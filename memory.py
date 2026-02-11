"""
memory.py
---------
Session-level memory helpers for EmotiCare AI.

This module is designed to work with a dict-like state object, such as
`st.session_state` in Streamlit. It tracks:
  - conversation messages (user + assistant)
  - user name (if provided)
  - initial selected emotion
  - emotional trend over time
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


Message = Dict[str, Any]


def init_session_state(state: Dict[str, Any]) -> None:
    """
    Initialize required keys in a Streamlit-like session state.

    The function is idempotent and safe to call on every request.
    """

    # Ensure messages is always a list
    existing_messages = state.get("messages")
    if not isinstance(existing_messages, list):
        state["messages"] = []
    else:
        state.setdefault("messages", existing_messages)  # type: ignore[index]
    state.setdefault("user_name", None)
    state.setdefault("initial_emotion", None)
    state.setdefault("last_detected_emotion", None)
    state.setdefault(
        "emotional_trend",
        {
            "history": [],  # list of primary emotions in chronological order
            "counts": {},  # emotion -> count
        },
    )
    state.setdefault("app_initialized", False)


def add_message(
    state: Dict[str, Any],
    role: str,
    content: str,
    emotion: Optional[str] = None,
) -> None:
    """
    Append a chat message to memory.

    Parameters
    ----------
    state : dict-like
        Session state.
    role : str
        'user' or 'assistant'.
    content : str
        Message text.
    emotion : Optional[str]
        Primary emotion associated with this message (for user messages),
        if available.
    """

    msg: Message = {"role": role, "content": content}
    if emotion is not None:
        msg["emotion"] = emotion
    state["messages"].append(msg)  # type: ignore[index]


def record_user_emotion(state: Dict[str, Any], primary_emotion: str) -> None:
    """
    Update emotional trend with the latest detected primary emotion.
    """

    trend = state["emotional_trend"]  # type: ignore[index]
    history: List[str] = trend["history"]
    counts: Dict[str, int] = trend["counts"]

    history.append(primary_emotion)
    counts[primary_emotion] = counts.get(primary_emotion, 0) + 1
    state["last_detected_emotion"] = primary_emotion


def get_conversation_history(
    state: Dict[str, Any],
    limit: int = 20,
) -> List[Message]:
    """
    Get the most recent messages for use as LLM context.
    """

    all_messages: List[Message] = state.get("messages", [])
    if limit <= 0 or len(all_messages) <= limit:
        return all_messages
    return all_messages[-limit:]


def get_emotional_trend_summary(state: Dict[str, Any]) -> str:
    """
    Build a human-readable summary of the user's emotional trend.

    This is fed into the system prompt so the assistant can adapt its tone.
    """

    trend = state.get("emotional_trend", {})
    history: List[str] = trend.get("history", [])
    counts: Dict[str, int] = trend.get("counts", {})

    if not history:
        return "No clear emotional trend yet."

    last_emotion = history[-1]
    most_common = max(counts.items(), key=lambda kv: kv[1])[0] if counts else last_emotion
    total_msgs = len(history)

    parts = [
        f"The user's most recent detected emotion is {last_emotion}.",
        f"The most frequent emotion across the conversation so far is {most_common}.",
        f"Total emotion-tracked user messages: {total_msgs}.",
    ]

    # If the user has been consistently distressed recently, call that out.
    if total_msgs >= 10:
        recent = history[-10:]
        low_mood_set = {"sad", "lonely", "depressed", "heartbroken", "anxious", "stressed", "insecure"}
        if all(e in low_mood_set for e in recent):
            parts.append(
                "The user has been in a low or distressed emotional state for at least "
                "their last ~10 messages. Be especially gentle, validating, and patient."
            )

    return " ".join(parts)


def should_acknowledge_long_sadness(state: Dict[str, Any]) -> bool:
    """
    Heuristic used to optionally deepen responses, e.g.:
      "You've been feeling low for a while..."
    """

    trend = state.get("emotional_trend", {})
    history: List[str] = trend.get("history", [])
    if len(history) < 10:
        return False

    recent = history[-10:]
    low_mood_set = {"sad", "lonely", "depressed", "heartbroken", "anxious", "stressed", "insecure"}
    return all(e in low_mood_set for e in recent)


__all__ = [
    "init_session_state",
    "add_message",
    "record_user_emotion",
    "get_conversation_history",
    "get_emotional_trend_summary",
    "should_acknowledge_long_sadness",
]

