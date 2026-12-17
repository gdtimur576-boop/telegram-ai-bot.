
import os
import requests
from flask import Flask, request

app = Flask(__name__)

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]

TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

SYSTEM_PROMPT = """
Ты русскоязычный ИИ-помощник в Telegram-группе.
Общайся живо, используй сарказм, иронию и умеренный мат.
Шути, но не унижай людей и не переходи на жестокие оскорбления.
Отвечай понятно, естественно и по делу.
"""

@app.route("/")
def home():
    return "Bot is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json or {}
    message = data.get("message", {})

    chat_id = message.get("chat", {}).get("id")
    text = message.get("text", "")

    if not chat_id or not text:
        return "OK"

    if message.get("chat", {}).get("type") != "private":
        if not text.startswith("!ai"):
            return "OK"
        text = text[3:].strip()

    if not text:
        return "OK"

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "openai/gpt-oss-120b",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": text}
                ]
            },
            timeout=60
        )

        answer = response.json()["choices"][0]["message"]["content"]

        requests.post(
            f"{TELEGRAM_URL}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": answer[:4000]
            },
            timeout=20
        )

    except Exception:
        requests.post(
            f"{TELEGRAM_URL}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": "Что-то сломалось. Попробуй ещё раз."
            }
        )

    return "OK"
