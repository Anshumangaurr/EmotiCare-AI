"""
main_app.py
-----------
Streamlit entry point for EmotiCare AI – Emotion-Aware Conversational Assistant.
Run with:
    streamlit run main_app.py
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
    "Happy","Sad","Lonely","Anxious","Stressed","Overthinking","Angry",
    "Confused","Tired","Motivated","Excited","Heartbroken","Neutral",
    "Depressed","Insecure",
]


# ===============================
# PAGE SETUP
# ===============================
def _setup_page_config() -> None:
    st.set_page_config(
        page_title="EmotiCare AI",
        page_icon="💙",
        layout="wide",
    )


# ===============================
# STYLES
# ===============================
def _apply_custom_styles() -> None:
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
        .emoticare-header p { color: #cbd5f5; font-size: 0.95rem; }

        .chat-container { padding: 0.5rem 0.3rem 1.5rem 0.3rem; }

        .chat-bubble-user {
            background: linear-gradient(135deg, #2563eb, #4f46e5);
            padding: 0.7rem 0.95rem;
            border-radius: 1rem 1rem 0.2rem 1rem;
            margin-bottom: 0.5rem;
            color: #f9fafb;
        }

        .chat-bubble-assistant {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(148, 163, 184, 0.5);
            padding: 0.7rem 0.95rem;
            border-radius: 1rem 1rem 1rem 0.2rem;
            margin-bottom: 0.5rem;
            color: #e5e7eb;
        }

        .chat-meta { font-size: 0.7rem; color: #9ca3af; margin-bottom: 0.15rem; }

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


# ===============================
# HEADER
# ===============================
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


# ===============================
# EMOTION SELECT SCREEN
# ===============================
def _emotion_selection_screen() -> None:
    st.subheader("How are you feeling today?")
    st.write("Select your current mood. You can explain more once chat starts.")

    name = st.text_input(
        "What should I call you? (optional)",
        value=st.session_state.get("user_name") or "",
        placeholder="e.g., Alex, Sam, Priya...",
    )
    if name.strip():
        st.session_state["user_name"] = name.strip()

    selected = st.radio(
        "Tap the option that feels closest:",
        EMOTION_OPTIONS,
        index=None,
        horizontal=True,
        label_visibility="collapsed",
    )

    if st.button("Start chatting 💬", disabled=selected is None, use_container_width=True):
        st.session_state["initial_emotion"] = selected
        st.session_state["stage"] = "chat"
        init_session_state(st.session_state)

        # Add greeting only once
        if len(st.session_state["messages"]) == 0:
            greeting = (
                "Hey, I'm really glad you're here. I'm EmotiCare — "
                "a supportive companion. What's on your mind?"
            )
            st.session_state["messages"].append(
                {"role": "assistant", "content": greeting}
            )

        st.rerun()


# ===============================
# SIDEBAR
# ===============================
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
        st.caption("EmotiCare is not a therapist. It's a safe emotional support space.")

        if st.button("Reset conversation"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


# ===============================
# CHAT SCREEN
# ===============================
def _chat_screen() -> None:
    init_session_state(st.session_state)
    _render_sidebar()

    st.subheader("Share what's on your mind")
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)

    for msg in st.session_state.get("messages", []):
        role = msg.get("role")
        content = msg.get("content", "")
        emotion = msg.get("emotion")

        meta = "You" if role == "user" else "EmotiCare"
        bubble = "chat-bubble-user" if role == "user" else "chat-bubble-assistant"

        emotion_html = ""
        if emotion and emotion.lower() in [e.lower() for e in CANONICAL_EMOTIONS + ["crisis"]]:
            label = "Crisis" if emotion == "crisis" else emotion.capitalize()
            emotion_html = f'<span class="emotion-pill">{label}</span>'

        st.markdown(
            f"""
            <div class="chat-meta">{meta}{emotion_html}</div>
            <div class="{bubble}">{content}</div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # USER INPUT
    user_input = st.chat_input("Type your message here...")

    if user_input and user_input.strip():
        with st.spinner("EmotiCare is thinking..."):
            reply, primary_emotion, used_safety = handle_user_message(
                user_input,
                st.session_state,
            )

        if primary_emotion:
            st.session_state["last_detected_emotion"] = primary_emotion

        st.rerun()


# ===============================
# MAIN
# ===============================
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
