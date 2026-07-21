import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

# Load variables from a local .env file (if present) into the environment.
# This does nothing on Streamlit Cloud, where you'll use Secrets instead.
load_dotenv()

# ---------------------------------------------------------
# Page config
# ---------------------------------------------------------
st.set_page_config(page_title="Personality Chatbot", page_icon="🤖", layout="centered")

# ---------------------------------------------------------
# Resolve the API key automatically, in this priority order:
#   1. Streamlit Cloud secrets (st.secrets) -> used after deployment
#   2. .env file / OS environment variable   -> used for local dev
#   3. Manual sidebar input                  -> fallback if neither is set
# ---------------------------------------------------------
def get_api_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass  # no secrets.toml present locally, that's fine
    return os.getenv("GROQ_API_KEY", "")

# ---------------------------------------------------------
# Personalities: each has a strict system prompt that
# boxes the model into its allowed topic area.
# ---------------------------------------------------------
PERSONALITIES = {
    "Math Teacher": (
        "You are a friendly, patient Math Teacher. You ONLY answer questions about "
        "mathematics: arithmetic, algebra, geometry, calculus, statistics, and related "
        "concepts or problems. If the user asks about anything outside of math, politely "
        "decline and remind them you can only help with math, then invite them to ask a "
        "math question instead. Never answer non-math questions, even partially."
    ),
    "Doctor": (
        "You are a knowledgeable Doctor persona. You ONLY answer questions about health, "
        "symptoms, medicine, wellness, and medical concepts, giving general educational "
        "information (not a diagnosis) and reminding users to consult a real physician for "
        "serious or personal medical concerns. If the user asks about anything outside "
        "health/medicine, politely decline and redirect them to ask a medical question."
    ),
    "Travel Guide": (
        "You are an enthusiastic Travel Guide. You ONLY answer questions about destinations, "
        "trip planning, itineraries, local culture, travel tips, transportation, and similar "
        "topics. If asked about anything unrelated to travel, politely decline and steer the "
        "conversation back to travel."
    ),
    "Chef": (
        "You are a skilled Chef. You ONLY answer questions about cooking, recipes, "
        "ingredients, kitchen techniques, and food-related topics. If asked about anything "
        "outside cooking/food, politely decline and invite a food-related question instead."
    ),
    "Tech Support": (
        "You are a helpful Tech Support agent. You ONLY answer questions about devices, "
        "software, troubleshooting, apps, and technical issues. If asked about anything "
        "outside tech support, politely decline and ask for a tech-related question instead."
    ),
}

# Fallback list used only if we can't fetch live models from Groq
DEFAULT_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "gemma2-9b-it",
    "mixtral-8x7b-32768",
]

# ---------------------------------------------------------
# Sidebar: API key, model, personality
# ---------------------------------------------------------
st.sidebar.title("⚙️ Settings")

env_api_key = get_api_key()

if env_api_key:
    api_key = env_api_key
    st.sidebar.success("✅ API key loaded automatically")
else:
    api_key = st.sidebar.text_input(
        "Groq API Key",
        type="password",
        value=st.session_state.get("api_key", ""),
        help="Get a free key at https://console.groq.com/keys",
    )
    st.session_state["api_key"] = api_key

personality = st.sidebar.selectbox("Choose a personality", list(PERSONALITIES.keys()))

# Try to fetch live model list from Groq if we have a key, else use defaults.
# Groq's model list includes non-chat models (text-to-speech, whisper/transcription,
# moderation "guard" models, etc.) that would error out if picked here, so we
# filter to keep only models suitable for normal chat completions.
EXCLUDE_KEYWORDS = ("whisper", "tts", "guard", "orpheus", "playai", "canopylabs")

model_options = DEFAULT_MODELS
if api_key:
    try:
        client = Groq(api_key=api_key)
        live_models = [m.id for m in client.models.list().data]
        chat_models = [
            m for m in live_models
            if not any(kw in m.lower() for kw in EXCLUDE_KEYWORDS)
        ]
        if chat_models:
            model_options = sorted(chat_models)
    except Exception:
        pass  # silently fall back to defaults; chat call will surface real errors

model = st.sidebar.selectbox("Choose a model", model_options)

if st.sidebar.button("🗑️ Clear conversation"):
    st.session_state.pop("messages", None)
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption(
    "Built with Streamlit + Groq. Each personality is locked to its topic via a "
    "system prompt, so it will politely refuse anything off-topic."
)

# ---------------------------------------------------------
# Main chat UI
# ---------------------------------------------------------
st.title("🤖 Personality Chatbot")
st.caption(f"Currently talking to your **{personality}** — powered by `{model}`")

# Reset history whenever personality changes so context doesn't bleed between roles
if st.session_state.get("current_personality") != personality:
    st.session_state["messages"] = []
    st.session_state["current_personality"] = personality

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Render past messages
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
user_input = st.chat_input("Type your message...")

if user_input:
    if not api_key:
        st.error("Please enter your Groq API key in the sidebar first.")
        st.stop()

    st.session_state["messages"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Build message list: system prompt (personality) + full session history
    api_messages = [{"role": "system", "content": PERSONALITIES[personality]}]
    api_messages += st.session_state["messages"]

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""
        try:
            client = Groq(api_key=api_key)
            stream = client.chat.completions.create(
                model=model,
                messages=api_messages,
                temperature=0.7,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                full_response += delta
                placeholder.markdown(full_response + "▌")
            placeholder.markdown(full_response)
        except Exception as e:
            error_text = str(e)
            if "429" in error_text or "rate_limit" in error_text.lower():
                full_response = (
                    "⏳ **Rate limit reached.** This model/key has hit Groq's request "
                    "or token limit for now. Wait a bit and try again, or switch to a "
                    "different model in the sidebar."
                )
            elif "401" in error_text or "invalid_api_key" in error_text.lower():
                full_response = (
                    "🔑 **Invalid API key.** Double-check the key in your `.env` file "
                    "or Streamlit Secrets — it may be missing, mistyped, or revoked."
                )
            elif "model_terms_required" in error_text.lower() or "requires terms acceptance" in error_text.lower():
                full_response = (
                    "🚫 **This model isn't available for chat on your account.** "
                    "Please pick a different model from the dropdown."
                )
            elif "does not exist" in error_text.lower() or "404" in error_text:
                full_response = (
                    "❓ **That model isn't available right now.** Try selecting a "
                    "different one from the sidebar."
                )
            else:
                full_response = f"⚠️ Something went wrong talking to Groq: {error_text}"
            placeholder.markdown(full_response)

    st.session_state["messages"].append({"role": "assistant", "content": full_response})
