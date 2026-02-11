"""
main_app.py
-----------
Streamlit entry point for EmotiCare AI – Emotion-Aware Conversational Assistant.

NOTE:
    In this environment there is a directory named `app.py`, so the main
    Streamlit file is named `main_app.py`.

    To run the app:
        streamlit run main_app.py

    In a fresh clone of this project you can also rename this file to
    `app.py` if you prefer that convention.
"""

from __future__ import annotations

from typing import List

import streamlit as st

from chatbot import handle_user_message
from emotion_model import CANONICAL_EMOTIONS
from memory import init_session_state


APP_TITLE = "EmotiCare AI 💙"
APP_SUBTITLE = "Your emotional support companion (not a therapist)"

EMOTION_OPTIONS: List[str] = [
    "Happy",
    "Sad",
    "Lonely",
    "Anxious",
    "Stressed",
    "Overthinking",
    "Angry",
    "Confused",
    "Tired",
    "Motivated",
    "Excited",
    "Heartbroken",
    "Neutral",
    "Depressed",
    "Insecure",
]


def _setup_page_config() -> None:
    st.set_page_config(
        page_title="EmotiCare AI",
        page_icon="💙",
        layout="wide",
    )


def _apply_custom_styles() -> None:
    """
    Inject custom CSS for a calm blue/purple theme and chat bubbles.
    """

    st.markdown(
        """
        <style>
        body {
            background: radial-gradient(circle at top, #1f3b70 0, #0b1020 50%, #050608 100%);
            color: #f5f5f5;
        }

        .main {
            background: linear-gradient(160deg, #101827 0%, #050b16 60%, #06040d 100%);
        }

        .emoticare-header h1 {
            font-weight: 800 !important;
            letter-spacing: 0.03em;
            background: linear-gradient(90deg, #60a5fa, #a855f7);
            -webkit-background-clip: text;
            color: transparent;
        }

        .emoticare-header p {
            color: #cbd5f5;
            font-size: 0.95rem;
        }

        .chat-container {
            padding: 0.5rem 0.3rem 1.5rem 0.3rem;
        }

        .chat-bubble-user {
            background: linear-gradient(135deg, #2563eb, #4f46e5);
            padding: 0.7rem 0.95rem;
            border-radius: 1rem 1rem 0.2rem 1rem;
            margin-bottom: 0.5rem;
            color: #f9fafb;
            font-size: 0.95rem;
        }

        .chat-bubble-assistant {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(148, 163, 184, 0.5);
            padding: 0.7rem 0.95rem;
            border-radius: 1rem 1rem 1rem 0.2rem;
            margin-bottom: 0.5rem;
            color: #e5e7eb;
            font-size: 0.95rem;
        }

        .chat-meta {
            font-size: 0.7rem;
            color: #9ca3af;
            margin-bottom: 0.15rem;
        }

        .emotion-pill {
            display: inline-block;
            border-radius: 999px;
            padding: 0.1rem 0.55rem;
            font-size: 0.7rem;
            background: rgba(37, 99, 235, 0.15);
            border: 1px solid rgba(96, 165, 250, 0.4);
            color: #bfdbfe;
            margin-left: 0.25rem;
        }

        .status-pill {
            display: inline-block;
            padding: 0.15rem 0.55rem;
            border-radius: 999px;
            font-size: 0.7rem;
            margin-right: 0.35rem;
        }

        .status-pill-soft {
            background: rgba(30, 64, 175, 0.4);
            color: #dbeafe;
        }

        .stChatInput textarea {
            border-radius: 999px !important;
            border: 1px solid rgba(75, 85, 99, 0.7) !important;
            background: rgba(15, 23, 42, 0.95) !important;
            color: #e5e7eb !important;
        }

        .stTextInput input {
            border-radius: 999px !important;
        }

        .stButton>button {
            border-radius: 999px;
            border: none;
            background: linear-gradient(90deg, #3b82f6, #8b5cf6);
            color: white;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_header() -> None:
    st.markdown(
        f"""
        <div class="emoticare-header">
            <h1>{APP_TITLE}</h1>
            <p>{APP_SUBTITLE}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _emotion_selection_screen() -> None:
    """
    First screen: ask the user how they are feeling and (optionally) their name.
    """

    st.subheader("How are you feeling today?")

    st.write(
        "Select the emotion that best captures your current mood. "
        "You can always share more details once we start chatting."
    )

    # Name input (asked once, optional)
    name = st.text_input(
        "What should I call you? (optional)",
        value=st.session_state.get("user_name") or "",
        placeholder="e.g., Alex, Sam, Priya...",
    )
    if name.strip():
        st.session_state["user_name"] = name.strip()

    # Emotion radio
    selected = st.radio(
        "Tap the option that feels closest:",
        EMOTION_OPTIONS,
        index=None,
        horizontal=True,
        label_visibility="collapsed",
    )

    st.write("")
    start_disabled = selected is None
    if st.button("Start chatting 💬", disabled=start_disabled, use_container_width=True):
        st.session_state["initial_emotion"] = selected
        st.session_state["stage"] = "chat"
        init_session_state(st.session_state)
        if not st.session_state["messages"]:
            # Friendly first greeting tailored to selected emotion
            base = "Hey, I'm really glad you're here."
            if selected:
                lower = selected.lower()
                if lower in {"sad", "lonely", "heartbroken", "depressed", "insecure"}:
                    base = (
                        "Hey, I'm really glad you reached out today. "
                        "You don't have to go through this alone."
                    )
                elif lower in {"anxious", "stressed", "overthinking"}:
                    base = (
                        "Hi, it's good to meet you here. We can slow things down together "
                        "and make some space for how you're feeling."
                    )
                elif lower in {"happy", "excited", "motivated"}:
                    base = (
                        "Hey, I love that you came by! I'd be happy to share this good energy with you."
                    )
            name_part = f" {st.session_state['user_name']}," if st.session_state.get("user_name") else ""
            greeting = (
                f"{base}{name_part} I'm EmotiCare, a friendly companion here to listen and support you. "
                "What’s on your mind right now?"
            )
            st.session_state["messages"].append({"role": "assistant", "content": greeting})
        st.rerun()


def _render_sidebar() -> None:
    with st.sidebar:
        st.markdown("### Session overview")

        initial = st.session_state.get("initial_emotion") or "Not set"
        last_detected = st.session_state.get("last_detected_emotion") or "Not yet detected"
        user_name = st.session_state.get("user_name") or "Friend"

        st.markdown(
            f"""
            <div>
                <span class="status-pill status-pill-soft">User: {user_name}</span><br/>
                <span class="status-pill status-pill-soft">Selected: {initial}</span><br/>
                <span class="status-pill status-pill-soft">Last detected: {last_detected}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")
        st.caption(
            "EmotiCare is *not* a therapist or medical tool. It’s a supportive space to share "
            "feelings, reflect, and feel a bit less alone."
        )

        if st.button("Reset conversation"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


def _chat_screen() -> None:
    """
    Main chat interface using Streamlit's chat components.
    """

    init_session_state(st.session_state)
    _render_sidebar()

    st.subheader("Share what's on your mind")

    st.markdown('<div class="chat-container">', unsafe_allow_html=True)

    # Render conversation so far (be defensive about unexpected types)
    for raw_msg in st.session_state["messages"]:
        if isinstance(raw_msg, dict):
            msg = raw_msg
        else:
            # Fallback: treat any stray non-dict value as an assistant message
            msg = {"role": "assistant", "content": str(raw_msg)}

        role = msg.get("role")
        content = msg.get("content", "")
        emotion = msg.get("emotion")

        if role == "user":
            meta = "You"
            bubble_class = "chat-bubble-user"
        else:
            meta = "EmotiCare"
            bubble_class = "chat-bubble-assistant"

        emotion_html = ""
        if emotion and emotion.lower() in [e.lower() for e in CANONICAL_EMOTIONS + ["crisis"]]:
            label = "Crisis" if emotion == "crisis" else emotion.capitalize()
            emotion_html = f'<span class="emotion-pill">{label}</span>'

        st.markdown(
            f"""
            <div class="chat-meta">{meta}{emotion_html}</div>
            <div class="{bubble_class}">{content}</div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # Chat input (bottom)
    user_input = st.chat_input("Type your message here...")
    if user_input:
        reply, primary_emotion, used_safety = handle_user_message(
            user_input,
            st.session_state,
        )
        st.session_state["last_detected_emotion"] = primary_emotion
        st.rerun()


def main() -> None:
    _setup_page_config()
    _apply_custom_styles()
    init_session_state(st.session_state)

    _render_header()

    stage = st.session_state.get("stage", "emotion_selection")
    if stage == "emotion_selection":
        _emotion_selection_screen()
    else:
        _chat_screen()


if __name__ == "__main__":
    main()

