# 🤖 Personality Chatbot — Streamlit + Groq

An interactive chatbot web app built with Streamlit and the Groq Cloud API. Users
pick from 5 AI personalities, each strictly limited to answering questions within
its own domain. Responses stream in real time and the conversation is remembered
for the length of the session.

## 🚀 Live Demo

Live App: _add your Streamlit Cloud URL here after deploying_

## ✨ Features

- **5 Distinct AI Personalities** — each enforced by a dedicated system prompt
- **Personality Enforcement** — politely refuses questions outside its domain
- **Live Model Selection** — model list is fetched dynamically from the Groq API
- **Streaming Responses** — replies stream token-by-token, like ChatGPT
- **Session Memory** — full conversation history maintained within the session
- **Auto-Reset** — switching personality clears the chat so context doesn't bleed
- **Auto-Loaded API Key** — reads your key from `.env` locally or Streamlit
  Secrets when deployed, with a manual input as fallback
- **New Chat Button** — one click to clear the conversation and start fresh

## 🎭 Personalities

| Personality | Allowed Topics |
|---|---|
| 🎓 Math Teacher | Arithmetic, algebra, geometry, calculus, statistics |
| 🩺 Doctor | Health, symptoms, medicine, wellness (informational only) |
| ✈️ Travel Guide | Destinations, itineraries, travel tips, planning |
| 👨‍🍳 Chef | Cooking, recipes, ingredients, kitchen techniques |
| 💻 Tech Support | Devices, software, troubleshooting, apps |

Each personality declines questions outside its scope and redirects the user
back to its own topic.

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.9+ | Core language |
| Streamlit | Web app framework |
| Groq Cloud API | LLM inference (Llama, Gemma, etc.) |
| python-dotenv | Loads the API key from a local `.env` file |

## 📁 Project Structure

```
groq-chatbot/
├── app.py               # Main Streamlit application (UI + personalities + API calls)
├── requirements.txt     # Python dependencies
├── .env                  # Local API key (NOT committed to GitHub)
├── .env.example          # Template showing the expected .env format
├── .gitignore            # Excludes .env and secrets from git
└── README.md             # This file
```

## 💡 How It Works

1. The user selects an AI model and a personality from the sidebar.
2. On every message, the app sends to the Groq API:
   - A **system prompt** (personality instructions) as the first message
   - The **full conversation history** so the model remembers context
   - The **new user message**
3. Groq streams the response back token-by-token, rendered live in the chat.
4. Switching personality automatically resets the conversation so the model
   doesn't carry over context from a different persona.

```
User Input
    │
    ▼
[System Prompt (personality)] + [Conversation History] + [New Message]
    │
    ▼
Groq API (selected model)
    │
    ▼
Streamed Response → Displayed in chat → Saved to session history
```

## ⚙️ Setup & Run Locally

```bash
git clone https://github.com/YOUR-USERNAME/groq-chatbot.git
cd groq-chatbot
pip install -r requirements.txt
```

Create a `.env` file in the project root:
```
GROQ_API_KEY=your-key-here
```

Get a free key at console.groq.com/keys.

Run the app:
```bash
streamlit run app.py
```

## ☁️ Deploy to Streamlit Cloud

1. Push this repo to GitHub (already done if you're reading this on GitHub 🙂).
2. Go to share.streamlit.io, sign in with GitHub.
3. Click **New app**, select this repo, branch, and set main file to `app.py`.
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "your-key-here"
   ```
5. Click **Deploy**.

## ⚠️ Known Limitation

Personality enforcement relies on the system prompt alone — like any LLM-based
guardrail, it is not 100% jailbreak-proof. A determined user could potentially
craft a prompt that breaks character. Stronger defenses (structured-output
classification, keyword pre-filtering, response-level checks) could be layered
on top in a future iteration.

## 👤 Author

Abubakar