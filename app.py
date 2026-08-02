"""
app.py
------
Module 8 (Frontend/UI) + Module 9 (Backend orchestration) + Module 7 (Feedback loop)

Run with:
    streamlit run app.py
"""

import json
import os
import datetime

import streamlit as st

from emotion_model import predict_emotion
from mood_food_data import get_recommendations, get_healthy_alternative, all_moods
from voice_utils import transcribe_audio
from image_utils import fetch_food_image

FEEDBACK_FILE = os.path.join(os.path.dirname(__file__), "feedback_log.json")
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "mood_history.json")

st.set_page_config(page_title="Mood-Based Food Recommender", page_icon="🍽️", layout="centered")

# ---------------------------------------------------------------------------
# Helpers: simple JSON-file "database" for feedback + mood history
# ---------------------------------------------------------------------------
def _load_json(path):
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def _save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def log_mood_history(mood, text, confidence):
    history = _load_json(HISTORY_FILE)
    history.append({
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "mood": mood,
        "text": text,
        "confidence": confidence,
    })
    _save_json(HISTORY_FILE, history)


def log_feedback(dish_name, mood, liked: bool):
    feedback = _load_json(FEEDBACK_FILE)
    feedback.append({
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "dish": dish_name,
        "mood": mood,
        "liked": liked,
    })
    _save_json(FEEDBACK_FILE, feedback)


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
st.title("🍽️ Mood-Based Food Recommendation System")
st.caption("NLP + Sentiment Analysis powered food recommendations")

with st.sidebar:
    st.header("About")
    st.write(
        "Type how you feel, and the system will detect your mood using "
        "NLP + a trained sentiment/emotion classifier, then recommend "
        "dishes that match it."
    )
    st.write("**Supported moods:**")
    st.write(", ".join(all_moods()))

    st.divider()
    st.subheader("📜 Recent Mood History")
    history = _load_json(HISTORY_FILE)
    if history:
        for h in reversed(history[-5:]):
            st.write(f"- `{h['timestamp'][11:16]}` **{h['mood']}** — \"{h['text'][:40]}\"")
    else:
        st.write("No history yet.")

st.subheader("How are you feeling right now?")

if "mood_text_input" not in st.session_state:
    st.session_state.mood_text_input = ""

tab_text, tab_voice = st.tabs(["⌨️ Type", "🎤 Speak"])

with tab_text:
    st.text_area(
        "Describe your mood in a sentence or two:",
        placeholder="e.g. I've had a long stressful day at work and I'm exhausted...",
        height=100,
        key="mood_text_input",
    )

with tab_voice:
    st.write("Record yourself describing how you feel:")
    audio_value = st.audio_input("Tap to record")
    if audio_value is not None:
        if st.button("📝 Transcribe & Use This"):
            with st.spinner("Transcribing your voice..."):
                transcript = transcribe_audio(audio_value)
            if transcript:
                st.session_state.mood_text_input = transcript
                st.success(f'Heard: "{transcript}" — switch to the Type tab to review, or just click Detect Mood below.')
                st.rerun()
            else:
                st.error(
                    "Sorry, couldn't understand that clearly. Please try again "
                    "(speak clearly, close to the mic) or use the Type tab instead."
                )

user_text = st.session_state.mood_text_input

col1, col2 = st.columns([1, 1])
with col1:
    detect_clicked = st.button("🔍 Detect Mood & Recommend", type="primary", use_container_width=True)
with col2:
    manual_mood = st.selectbox("...or pick your mood manually", ["(auto-detect)"] + all_moods())

if detect_clicked or manual_mood != "(auto-detect)":
    if manual_mood != "(auto-detect)":
        mood = manual_mood
        confidence = 1.0
        sentiment = {}
        all_scores = {}
    else:
        if not user_text.strip():
            st.warning("Please describe how you're feeling, or pick a mood manually.")
            st.stop()
        result = predict_emotion(user_text)
        mood = result["mood"]
        confidence = result["confidence"]
        sentiment = result["sentiment"]
        all_scores = result["all_scores"]
        log_mood_history(mood, user_text, confidence)

    st.divider()
    st.subheader(f"Detected Mood: **{mood.capitalize()}**")

    if confidence:
        st.progress(min(confidence, 1.0), text=f"Confidence: {confidence * 100:.1f}%")

    if sentiment:
        c1, c2, c3 = st.columns(3)
        c1.metric("Positive", f"{sentiment.get('pos', 0):.2f}")
        c2.metric("Neutral", f"{sentiment.get('neu', 0):.2f}")
        c3.metric("Negative", f"{sentiment.get('neg', 0):.2f}")

    if all_scores:
        with st.expander("See full emotion probability breakdown"):
            st.bar_chart(all_scores)

    st.divider()
    st.subheader("🍲 Recommended For You")

    recommendations = get_recommendations(mood, top_n=3)

    for dish in recommendations:
        with st.container(border=True):
            img_col, info_col = st.columns([1, 2])

            with img_col:
                image_url = fetch_food_image(dish["name"], dish.get("image_query"))
                st.image(image_url, use_container_width=True)

            with info_col:
                st.markdown(f"### {dish['name']}  \n*{dish['cuisine']} cuisine*")
                st.write(dish["description"])
                tag_str = " ".join([f"`{t}`" for t in dish["tags"]])
                st.markdown(
                    f"{tag_str}  \n🌶️ Spice level: {dish['spice_level']}/3  "
                    f"&nbsp;&nbsp;|&nbsp;&nbsp; 🤗 Comfort index: {dish['comfort_index']}/5"
                )

                alt = get_healthy_alternative(dish["name"])
                if alt:
                    st.info(f"💡 Healthier alternative: {alt}")

            fcol1, fcol2, _ = st.columns([1, 1, 4])
            if fcol1.button("👍", key=f"up_{dish['name']}"):
                log_feedback(dish["name"], mood, True)
                st.toast(f"Thanks! Feedback recorded for {dish['name']}")
            if fcol2.button("👎", key=f"down_{dish['name']}"):
                log_feedback(dish["name"], mood, False)
                st.toast(f"Got it — we'll adjust future picks for {dish['name']}")

st.divider()
st.caption("Prototype system — mood/food mappings are illustrative, not medical or nutritional advice.")