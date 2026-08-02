# Mood-Based Food Recommendation System (Runnable Prototype)

A working prototype implementing:
- **NLP preprocessing** (text cleaning)
- **Sentiment analysis** (VADER — positive/negative/neutral + intensity)
- **Emotion classification** (TF-IDF + Logistic Regression trained on a seed dataset of 8 mood classes)
- **Mood → Food mapping engine** (rule-based knowledge base)
- **Recommendation + feedback loop** (thumbs up/down logged locally)
- **Food images** for each recommendation (fetched from Wikimedia Commons, with a placeholder fallback)
- **Voice-to-text input** — record your mood by speaking, alongside the text box
- **Streamlit web UI**

## 1. Setup (VS Code)

1. Open this folder (`mood_food_app`) in VS Code.
2. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```
   python -m venv venv
   venv\Scripts\activate
   ```

   **macOS / Linux:**
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## 2. Run the app

```
streamlit run app.py
```

This opens the app in your browser at `http://localhost:8501`.

## 3. How it works

1. Either **type** a sentence describing your mood (e.g. *"I've had a long stressful day"*),
   or switch to the **🎤 Speak** tab, record yourself, and click "Transcribe & Use This"
   — `voice_utils.py` sends the recording to a free speech-to-text engine and fills
   the mood text automatically.
2. `emotion_model.py` cleans the text, runs it through VADER for sentiment polarity,
   and through a trained TF-IDF + Logistic Regression classifier for the fine-grained
   mood label (happy, sad, stressed, angry, bored, energetic, romantic, lonely).
3. `mood_food_data.py` looks up dishes mapped to that mood and returns the top 3.
4. `image_utils.py` fetches a representative photo for each dish from Wikimedia
   Commons (falls back to a text placeholder if no image is found or you're offline).
5. The Streamlit UI (`app.py`) displays the mood, confidence, sentiment breakdown,
   and food cards with images — plus 👍/👎 feedback buttons that log to
   `feedback_log.json`, and mood history logged to `mood_history.json`.

## 4. Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit frontend + orchestration (Modules 7, 8, 9) |
| `emotion_model.py` | NLP preprocessing + sentiment/emotion classifier (Modules 2, 3) |
| `mood_food_data.py` | Mood-to-food knowledge base (Module 4) |
| `image_utils.py` | Fetches a food photo per dish (Wikimedia Commons + placeholder fallback) |
| `voice_utils.py` | Converts recorded speech to text (SpeechRecognition + Google Web Speech) |
| `requirements.txt` | Python dependencies |
| `feedback_log.json` / `mood_history.json` | Auto-created at runtime to store feedback/history |

## 4b. Notes on voice input

- Uses Streamlit's built-in `st.audio_input` mic recorder — no extra browser
  plugins needed, just allow microphone access when prompted.
- Transcription uses the free Google Web Speech API via the `SpeechRecognition`
  package. It requires an internet connection and works well for short, clear
  sentences, but is rate-limited and not meant for heavy production use.
- For a production-grade or offline setup, swap `voice_utils.py` to use
  OpenAI Whisper (`pip install openai-whisper`) or the Whisper API instead.

## 5. Improving accuracy (next steps)

The classifier currently trains on ~50 hand-written seed sentences, so confidence
scores will be modest. To improve it:
- Expand `TRAINING_DATA` in `emotion_model.py` with more real examples per mood
  (aim for 100+ per class), or
- Swap in a pretrained HuggingFace emotion model, e.g.:
  ```python
  from transformers import pipeline
  classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base")
  ```
  (requires `pip install transformers torch`, and downloads a model on first run).

## 6. Known prototype limitations

- Mood-food mappings are illustrative, not medically or nutritionally validated.
- Feedback/history are stored in local JSON files, not a real database — fine for
  a demo/college project, swap for SQLite/PostgreSQL for production use.
