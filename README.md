# EmotiCare AI 💙 – Emotion-Aware Conversational Assistant

EmotiCare AI is an **emotion-aware, empathetic chat companion** designed to help users feel heard, supported, and less alone.  
It is **not** a medical, diagnostic, or therapy tool – it behaves like a **caring friend** who listens, reflects, and gently encourages healthy self-care.

---

## Overview

**Goal**: Support people who are feeling lonely, stressed, or dealing with mild depressive feelings by providing a safe, warm, and emotionally intelligent conversation space.

EmotiCare AI:

- **Understands emotions** in real time using a HuggingFace emotion classifier.
- **Adapts tone** of responses based on current and past emotions.
- **Remembers** the user’s name, initial mood, and emotional trend across the session.
- **Includes a safety layer** for high‑risk self-harm or suicide-related phrases.
- **Runs in a modern Streamlit UI** with an emotion selection screen and chat interface.

> ⚠️ **Important**: EmotiCare AI is *not* a replacement for therapy or professional help.  
> It does **not** provide diagnoses or medical advice.

---

## Features

- **Emotion Selection Screen (Landing Page)**
  - Asks: **“How are you feeling today?”**
  - User selects from 12–15 emotions:
    - Happy, Sad, Lonely, Anxious, Stressed, Overthinking, Angry, Confused,
      Tired, Motivated, Excited, Heartbroken, Neutral, Depressed, Insecure.
  - Optional: user can share their **name** so the assistant can address them personally.
  - After selection → transitions into the chat interface with a tailored greeting.

- **Real-Time Emotion Detection (NLP)**
  - Uses HuggingFace model:  
    `j-hartmann/emotion-english-distilroberta-base`
  - Implemented in `emotion_model.py` with a `detect_emotion(text)` function.
  - Returns canonical emotions like: `happy`, `sad`, `angry`, `fear`, `neutral`, `love`, `surprise`  
    plus a `"primary_emotion"` key.

- **Empathetic AI Chatbot Brain**
  - Uses OpenAI Chat Completions (GPT‑4‑class model) via the `openai` Python SDK.
  - Personality:
    - Very empathetic, friendly, and non-judgmental.
    - Feels like a **caring best friend**, not a robot.
    - Tone and wording adapt to the user’s emotion (e.g., soothing for anxiety, warm & excited for happiness).
  - Implemented in `chatbot.py`.

- **System Prompt Engineering**
  - Dynamic system prompt combines:
    - User’s **selected emotion** from the first screen.
    - **Current detected emotion** from each message.
    - A **summary of emotional trends** over the whole session.
  - Implemented in `prompts.py` via `build_system_prompt(...)`.
  - Prompt enforces:
    - No medical or diagnostic language.
    - Warm, human, conversational tone.
    - Suggestions like journaling, breathing, talking to friends – **as gentle options**.

- **Safety Layer (High‑Risk Phrases)**
  - Implemented in `safety_filter.py`.
  - Detects phrases like:
    - “I want to die”, “suicide”, “end my life”, “no reason to live”, etc.
  - If triggered, the app:
    - Responds with a **templated, empathetic crisis-safe message**.
    - Encourages reaching out to trusted people.
    - Suggests seeking professional help or contacting emergency services / hotlines.
    - **Never** pretends to be a therapist or gives medical advice.

- **Memory & Emotional Trend**
  - Implemented in `memory.py`.
  - Tracks:
    - User messages & assistant replies.
    - User’s name.
    - Initial selected emotion.
    - A history of detected primary emotions.
  - Provides:
    - A **trend summary** added to the system prompt.
    - A heuristic to notice when the user has been low for many messages, enabling deeper empathy like:  
      “You’ve been feeling low for a while. Want to talk about what’s been weighing on you?”

- **Streamlit UI**
  - Implemented in `main_app.py` (can be renamed to `app.py` in a fresh project).
  - Two main stages:
    1. **Emotion Selection Screen**
    2. **Chat Screen**
  - UI Style:
    - Calm blue/purple gradient theme.
    - **Chat bubbles** for user vs. EmotiCare messages.
    - Sidebar with:
      - User name.
      - Selected starting emotion.
      - Last detected emotion.
    - Emotion “pills” near messages (e.g., `Sad`, `Anxious`, `Crisis`).

---

## Tech Stack

- **Language**: Python
- **Frontend / UI**: Streamlit
- **LLM Backend**: OpenAI Chat Completions (GPT‑4‑class model, configurable)
- **Emotion Detection**: HuggingFace Transformers  
  Model: `j-hartmann/emotion-english-distilroberta-base`
- **State & Memory**: Streamlit session state (`st.session_state`)

---

## Project Structure

All files live under the `EmotiCare` (or `EmotiCare-AI`) project root:

```text
.
├── main_app.py          # Streamlit UI (emotion selection + chat)
├── chatbot.py           # Core conversation logic / OpenAI integration
├── emotion_model.py     # HuggingFace emotion model wrapper
├── safety_filter.py     # Crisis / self-harm detection & safe responses
├── prompts.py           # Dynamic system prompt construction
├── memory.py            # Session memory & emotional trend tracking
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

> Note: In this environment `app.py` is a directory, so the main entry file is `main_app.py`.  
> In a clean repo you can use `app.py` instead and run `streamlit run app.py`.

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/EmotiCare-AI.git
cd EmotiCare-AI
```

### 2. Create & Activate a Virtual Environment (Recommended)

```bash
python -m venv .venv

# Windows
.venv\\Scripts\\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> The first run may take a bit longer while the HuggingFace model and `torch` are downloaded.

### 4. Configure OpenAI API Key

Set the `OPENAI_API_KEY` environment variable:

```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY="your_api_key_here"

# macOS / Linux
export OPENAI_API_KEY="your_api_key_here"
```

You can also use a `.env` file (with `python-dotenv`) or Streamlit's `secrets.toml` if you prefer.

---

## Running the App

From the project root:

```bash
streamlit run main_app.py
```

Then open the displayed local URL (usually `http://localhost:8501`) in your browser.

> In a clean project where `app.py` is a file (not a directory), you can instead run:
>
> ```bash
> streamlit run app.py
> ```

---

## How It Works (High-Level Flow)

1. **User opens the app**
   - Sees the EmotiCare branding and “How are you feeling today?” screen.
   - Optionally types their name.
   - Selects an emotion like *Sad*, *Anxious*, or *Excited*.

2. **Chat screen initializes**
   - EmotiCare sends a warm, emotion-aware greeting.
   - Session state is initialized (`memory.init_session_state`).

3. **Each time the user sends a message**
   - `safety_filter.check_crisis(...)` runs:
     - If a crisis phrase is detected:
       - Responds with `build_crisis_response(...)` – a carefully written supportive message.
       - Marks the message with an emotion tag like `Crisis`.
       - **Does not** rely solely on the LLM for safety-critical content.
   - If not crisis:
     - `emotion_model.detect_emotion(text)` infers emotion scores and primary emotion.
     - Memory is updated with the message and primary emotion.
     - `memory.get_emotional_trend_summary(...)` builds a trend description.
     - `prompts.build_system_prompt(...)` constructs a rich, dynamic system prompt including:
       - Initial emotion.
       - Current emotion.
       - Emotional trend summary.
     - `chatbot.handle_user_message(...)` calls OpenAI with:
       - System prompt.
       - Recent conversation history (from memory).
       - Temperature ≈ `0.7`.
     - The assistant’s reply is:
       - Stored in memory.
       - Displayed in the Streamlit chat UI.

4. **Emotional trend & deepening empathy**
   - If the user has been feeling low (e.g., sad/lonely/anxious) for many messages:
     - `memory.should_acknowledge_long_sadness(...)` returns `True`.
     - EmotiCare appends a gentle acknowledgment like:
       - “You’ve been feeling low for a while. Want to talk about what’s been weighing on you?”

---

## Screenshots (Placeholders)

You can add screenshots for your GitHub and portfolio:

- **Emotion Selection Screen**  
  `![EmotiCare AI – Emotion Selection](screenshots/emotion-selection.png)`

- **Chat Screen**  
  `![EmotiCare AI – Chat Interface](screenshots/chat-interface.png)`

Create a `screenshots/` folder in the repo and add your images there.

---

## Using This Project on Your Resume

**Suggested bullet points:**

- Built **EmotiCare AI**, an **emotion-aware conversational assistant** using Python, Streamlit, OpenAI GPT, and HuggingFace Transformers.
- Implemented **real-time emotion detection** (DistilRoBERTa emotion model) to dynamically adapt the chatbot’s tone and responses.
- Designed a **safety layer** that detects high‑risk self-harm phrases and responds with templated, crisis-safe messaging that encourages seeking professional help.
- Engineered a **memory system** leveraging Streamlit session state to track conversation history and emotional trends over time.
- Developed a **modern, responsive UI** with emotion selection, chat bubbles, and live emotion indicators suitable for portfolio and production-style demos.

---

## Extensibility Ideas

If you want to extend EmotiCare AI further:

- Swap in **Gemini** or other LLM providers via a configuration flag.
- Add **multi-language support** for emotion detection and responses.
- Log anonymous, consented conversation statistics to analyze aggregate emotional trends.
- Add **journaling mode**, breathing exercise guides, or daily check-in streaks.
- Integrate with a small database (e.g., SQLite, Supabase) to persist sessions beyond a single browser run.

---

## Disclaimer

EmotiCare AI is intended purely for **emotional support and reflection**, not for crisis intervention or professional mental health care.

- It **does not** diagnose, treat, or prevent any condition.
- It should **never** be used as a substitute for professional psychological, psychiatric, or medical advice.
- If you or someone you know is in immediate danger or considering self-harm, please contact your local emergency services or a trusted crisis hotline right away.

