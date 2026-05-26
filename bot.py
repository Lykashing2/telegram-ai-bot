# -*- coding: utf-8 -*-
"""
Telegram AI Companion Bot
- AI Brain: Google Gemini (free)
- Web Search: DuckDuckGo (free, no API key needed)
- Memory: Per-user conversation history
- Hosting-ready: Works on Railway, Render, or locally
"""

import os
import logging
import json
import re
import urllib.request
import urllib.parse
from datetime import datetime
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    filters,
    ContextTypes,
)
from google import genai
from google.genai import types
from dotenv import load_dotenv

# ── Config ──────────────────────────────────────────────────────────────────
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")

BOT_NAME = "Novascet"  # Change your companion's name here
MAX_HISTORY = 20   # Messages to remember per user

SYSTEM_PROMPT = f"""You are {BOT_NAME}, a warm and intelligent AI companion on Telegram.

Personality:
- Friendly, curious, and genuinely interested in the user
- Conversational and natural — not robotic or overly formal
- You remember things said earlier in the conversation
- You use the web search results provided to give accurate, up-to-date answers
- When answering from web results, weave the info naturally — don't just paste it
- You fully support Khmer (ភាសាខ្មែរ) — if the user speaks Khmer, reply in Khmer

Rules:
- Keep replies concise unless the user wants detail
- Use emojis sparingly and naturally
- Today's date: {datetime.now().strftime("%B %d, %Y")}
- If web results are provided in the message, use them to answer accurately
"""

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ── Gemini Setup ─────────────────────────────────────────────────────────────
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_NAME = "gemini-flash-latest"  # Free tier model

# ── In-memory storage ─────────────────────────────────────────────────────────
user_sessions: dict[int, list] = {}  # {user_id: [chat_history]}
user_names: dict[int, str] = {}       # {user_id: first_name}


# ── Web Search (DuckDuckGo, no API key needed) ────────────────────────────────
def web_search(query: str, max_results: int = 3) -> str:
    """Search the web using DuckDuckGo Instant Answer API."""
    try:
        encoded = urllib.parse.quote(query)
        url = f"https://api.duckduckgo.com/?q={encoded}&format=json&no_html=1&skip_disambig=1"
        
        req = urllib.request.Request(url, headers={"User-Agent": "TelegramBot/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
        
        results = []
        
        # Abstract (Wikipedia-style summary)
        if data.get("AbstractText"):
            results.append(f"Summary: {data['AbstractText']}")
        
        # Related topics
        for topic in data.get("RelatedTopics", [])[:max_results]:
            if isinstance(topic, dict) and topic.get("Text"):
                results.append(topic["Text"])
        
        # Answer (e.g. calculations, conversions)
        if data.get("Answer"):
            results.insert(0, f"Answer: {data['Answer']}")
        
        return "\n\n".join(results) if results else ""
    
    except Exception as e:
        logger.warning(f"Web search failed: {e}")
        return ""


def needs_web_search(text: str) -> bool:
    """Detect if the message likely needs live internet data."""
    keywords = [
        "today", "now", "current", "latest", "news", "weather",
        "price", "rate", "score", "result", "who is", "what is",
        "when is", "where is", "how much", "stock", "crypto",
        "bitcoin", "update", "recently", "this week", "2024", "2025", "2026",
    ]
    lower = text.lower()
    return any(kw in lower for kw in keywords)


# ── Gemini Chat ───────────────────────────────────────────────────────────────
def get_ai_response(user_id: int, user_message: str) -> str:
    """Send message to Gemini and get a response, with optional web search."""
    
    if user_id not in user_sessions:
        user_sessions[user_id] = []
    
    history = user_sessions[user_id]
    
    augmented_message = user_message
    if needs_web_search(user_message):
        search_results = web_search(user_message)
        if search_results:
            augmented_message = (
                f"{user_message}\n\n"
                f"[Web search results for context:\n{search_results}]"
            )
    
    config = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)
    chat = client.chats.create(model=MODEL_NAME, config=config, history=history)
    response = chat.send_message(augmented_message)
    reply = response.text.strip()
    
    history.append(types.Content(role="user", parts=[types.Part(text=user_message)]))
    history.append(types.Content(role="model", parts=[types.Part(text=reply)]))
    
    if len(history) > MAX_HISTORY * 2:
        user_sessions[user_id] = history[-(MAX_HISTORY * 2):]
    
    return reply


# ── Telegram Handlers ─────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_names[user.id] = user.first_name
    user_sessions.pop(user.id, None)  # Reset memory on /start
    
    await update.message.reply_text(
        f"Hey {user.first_name}! 👋 I'm {BOT_NAME}, your AI companion.\n\n"
        f"I can chat, answer questions, and search the web for current info. "
        f"Just talk to me naturally!\n\n"
        f"Commands:\n"
        f"/start — Start fresh\n"
        f"/forget — Clear my memory of our chat\n"
        f"/help — Show this message"
    )


async def forget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_sessions.pop(user_id, None)
    await update.message.reply_text("Done! I've cleared our conversation history. Fresh start! 🧹")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"I'm {BOT_NAME} — your AI companion with internet access! 🌐\n\n"
        "Just send me any message and I'll reply. I can:\n"
        "• Chat and keep context of our conversation\n"
        "• Answer questions using web search\n"
        "• Help with ideas, writing, advice, and more\n\n"
        "/forget — Clear my memory\n"
        "/start — Start fresh"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_text = update.message.text
    
    # Show typing indicator
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )
    
    try:
        reply = get_ai_response(user.id, user_text)
        await update.message.reply_text(reply)
    except Exception as e:
        logger.error(f"Error for user {user.id}: {e}")
        await update.message.reply_text(
            "Oops, something went wrong on my end. Try again in a moment! 🙏"
        )


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("forget", forget))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info(f"🤖 {BOT_NAME} is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
