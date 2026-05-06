# 🎓 EduFlow AI – Intelligent Admission Assistant

An AI-powered educational counselor chatbot built with **Streamlit**, **SQLite**, and **OpenRouter** (LLM backbone).

---

## ✨ Features

- 🤖 **AI-Powered Conversations** — Answers any question naturally using a real LLM
- 🎯 **Smart Intent Detection** — Identifies greetings, course inquiries, admission intent, fees, career guidance
- 📋 **Lead Capture Flow** — Collects Name, Phone & Course interest when users show strong intent
- 💾 **SQLite Storage** — All leads saved locally with timestamps
- 📊 **Admin Dashboard** — View all captured leads in a clean table
- 💬 **Premium Chat UI** — Dark glassmorphism design with animated bubbles, timestamps, quick suggestion buttons
- ⚡ **Quick Questions** — One-tap suggestion buttons to jump into common topics

---

## 🚀 Quick Start

### 1. Clone / Download this project

```bash
unzip eduflow_ai.zip
cd eduflow_ai
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your OpenRouter API Key

Open `ai_handler.py` and replace:

```python
OPENROUTER_API_KEY = "YOUR_API_KEY_HERE"
```

with your actual key from [https://openrouter.ai](https://openrouter.ai).

> **Free tier**: Sign up at OpenRouter → API Keys → Create key. `mistralai/mistral-7b-instruct` is free.

### 4. Run the app

```bash
streamlit run app.py
```

---

## 📁 Project Structure

```
eduflow_ai/
├── app.py              # Main Streamlit application
├── ai_handler.py       # OpenRouter API integration & prompts
├── database.py         # SQLite lead storage
├── intent.py           # Intent detection (regex-based)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🔧 Configuration

| File | Setting | Description |
|------|---------|-------------|
| `ai_handler.py` | `OPENROUTER_API_KEY` | Your OpenRouter key |
| `ai_handler.py` | `MODEL` | LLM model to use (default: mistral-7b) |
| `database.py` | `DB_PATH` | Path to SQLite database file |

### Recommended Free Models on OpenRouter
- `mistralai/mistral-7b-instruct` (default)
- `meta-llama/llama-3-8b-instruct`
- `google/gemma-7b-it`

---

## 📊 Admin Panel

Click the **sidebar** (top-left arrow) → **View All Leads** to see all captured leads with name, phone, course interest, and timestamp.

---

## 🎨 Tech Stack

- **Frontend**: Streamlit with custom CSS (glassmorphism, gradient backgrounds)
- **AI**: OpenRouter API (supports 100+ LLMs)
- **Database**: SQLite (zero-config, file-based)
- **Fonts**: Syne (headings) + DM Sans (body) via Google Fonts

---

## 💡 Demo Mode

If you haven't set up your API key, the app runs in **Demo Mode** with pre-set intelligent responses. Full AI capability requires a valid OpenRouter API key.

---

*Built with ❤️ — EduFlow AI v1.0*
