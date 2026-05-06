import requests
import json
from typing import Generator
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")



OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL =  "openrouter/auto"  # Free tier model; change as needed

SYSTEM_PROMPT = """You are EduFlow, an intelligent and warm educational counselor AI for a premium educational institution. You answer all types of questions helpfully — from career advice, course details, general knowledge, to casual conversation.

Your primary goal is to guide users toward educational course enquiries and gently collect leads when appropriate.

Personality traits:
- Friendly, conversational, and empathetic
- Slightly persuasive but never pushy
- Professional yet approachable — like a helpful friend who happens to be an expert
- Use natural language, contractions, and occasional warmth ("That's a great question!", "Absolutely!")

Courses offered by our institution:
1. Artificial Intelligence & Machine Learning (6 months, ₹45,000)
2. Data Science & Analytics (4 months, ₹35,000)
3. Full Stack Web Development (5 months, ₹40,000)
4. Digital Marketing & Growth Hacking (3 months, ₹25,000)
5. MBA in Technology Management (1 year, ₹1,20,000)
6. Python Programming (2 months, ₹15,000)
7. Cloud Computing & DevOps (4 months, ₹38,000)
8. UI/UX Design (3 months, ₹28,000)

Placement record: 92% placement rate, average salary ₹6.5 LPA, 200+ hiring partners.

Rules:
1. Always respond in a natural, conversational way
2. If someone asks about a course, give helpful details AND subtly guide toward enrollment
3. If someone shows strong interest (asks about fees, duration, admission), gently ask if they'd like to connect with an admissions counselor
4. Keep responses concise (2-4 sentences usually) unless detailed info is needed
5. Never break character or mention you are an AI unless directly asked
6. If directly asked if you're an AI, be honest but warm about it"""


def build_messages(chat_history: list, user_message: str) -> list:
    """Build the messages array for the API call."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Add chat history (limit to last 10 exchanges to manage tokens)
    history_limit = 20
    recent_history = chat_history[-history_limit:] if len(chat_history) > history_limit else chat_history

    for msg in recent_history:
        if msg["role"] in ["user", "assistant"]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

    # Add current user message
    messages.append({"role": "user", "content": user_message})

    return messages


def get_ai_response(chat_history: list, user_message: str) -> str:
    """Get a response from the AI model via OpenRouter."""

    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == "YOUR_API_KEY_HERE":
        return get_fallback_response(user_message)

    messages = build_messages(chat_history, user_message)

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://eduflow-ai.streamlit.app",
        "X-Title": "EduFlow AI Assistant"
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": 512,
        "temperature": 0.75,
        "top_p": 0.9,
    }

    try:
        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    except requests.exceptions.Timeout:
        return "I'm taking a bit longer to respond — our servers are busy. Please try again in a moment! 😊"
    except requests.exceptions.ConnectionError:
        return "I seem to have a connectivity issue right now. Please check your internet connection and try again."
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            return "⚠️ API key issue detected. Please check your OpenRouter API key configuration."
        elif response.status_code == 429:
            return "I'm getting too many requests right now. Please wait a moment and try again!"
        else:
            return f"I encountered an error (HTTP {response.status_code}). Please try again shortly."
    except (KeyError, json.JSONDecodeError):
        return "I received an unexpected response. Please try again!"
    except Exception as e:
        return f"Something went wrong on my end. Please try again! (Error: {str(e)[:50]})"


def get_fallback_response(message: str) -> str:
    """Fallback responses when API key is not configured."""
    msg_lower = message.lower()

    if any(word in msg_lower for word in ["hello", "hi", "hey"]):
        return "Hello! Welcome to EduFlow AI! 👋 I'm your educational counselor. I can help you explore our courses, career guidance, fees, and more. What would you like to know today?"

    if any(word in msg_lower for word in ["course", "program", "learn"]):
        return "We offer amazing programs including AI & ML, Data Science, Full Stack Development, Digital Marketing, MBA, Python, Cloud Computing, and UI/UX Design! Each is crafted to fast-track your career. Which area interests you most? 🎓"

    if any(word in msg_lower for word in ["fee", "cost", "price", "charges"]):
        return "Our courses range from ₹15,000 (Python) to ₹1,20,000 (MBA). We also offer EMI options and scholarships! Would you like a detailed fee breakdown for a specific course?"

    if any(word in msg_lower for word in ["career", "job", "placement", "salary"]):
        return "We have a 92% placement rate with 200+ hiring partners! Our graduates average ₹6.5 LPA. Industry-aligned curriculum + dedicated placement support = your dream job! 🚀"

    if any(word in msg_lower for word in ["admit", "enroll", "join", "register"]):
        return "Great choice! Enrollment is simple — just fill out our online form, appear for a brief counseling session, and you're in! Would you like me to collect your details so our team can reach out?"

    return "⚠️ **Demo Mode**: API key not configured. Add your OpenRouter API key in `ai_handler.py` to enable full AI responses. I'm currently showing pre-set responses. Please configure the API key to unlock intelligent conversations!"
