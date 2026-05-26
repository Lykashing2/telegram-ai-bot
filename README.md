# 🤖 Telegram AI Companion Bot

A smart Telegram bot powered by **Google Gemini** (free!) with live web search
and per-user conversation memory. No paid API required to get started.

---

## ✨ Features

- 💬 Natural conversation with memory (remembers context within a session)
- 🌐 Live web search — answers questions about current events, prices, news
- 🧠 Powered by Gemini 1.5 Flash (Google's free AI model)
- 🔄 Per-user memory — each user gets their own conversation
- ☁️ Ready to deploy on Railway or Render (free hosting)

---

## 🚀 Quick Start (Run Locally)

### Step 1 — Get Your Telegram Bot Token

1. Open Telegram → search **@BotFather**
2. Send `/newbot`
3. Follow the prompts and copy your **Bot Token**

### Step 2 — Get Your Gemini API Key (Free)

1. Go to → https://aistudio.google.com/app/apikey
2. Click **"Create API Key"**
3. Copy the key

### Step 3 — Set Up the Project

```bash
# Clone or download this folder, then:
cd telegram-ai-bot

# Install dependencies
pip install -r requirements.txt

# Copy the env template
cp .env.example .env
```

Edit `.env` and fill in your keys:
```
TELEGRAM_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### Step 4 — Run It

```bash
python bot.py
```

Your bot is live! Open Telegram and message it.

---

## ☁️ Deploy to Railway (Free, 24/7)

Railway gives you free hosting so your bot runs even when your PC is off.

1. Push your code to a **GitHub repo** (don't commit `.env`!)
2. Go to → https://railway.app
3. Click **"New Project"** → **"Deploy from GitHub"**
4. Select your repo
5. Go to **Variables** tab → add:
   - `TELEGRAM_TOKEN` = your token
   - `GEMINI_API_KEY` = your key
6. Click **Deploy** — done! ✅

---

## ☁️ Deploy to Render (Alternative Free Host)

1. Push code to GitHub (without `.env`)
2. Go to → https://render.com
3. Click **"New"** → **"Web Service"** (choose **Background Worker** type)
4. Connect your GitHub repo
5. Set environment variables:
   - `TELEGRAM_TOKEN`
   - `GEMINI_API_KEY`
6. Build command: `pip install -r requirements.txt`
7. Start command: `python bot.py`
8. Deploy ✅

---

## 🎨 Customization

### Change the Bot's Name & Personality
Edit `bot.py`:
```python
BOT_NAME = "Nova"  # Change to any name you like
```

And customize the `SYSTEM_PROMPT` to give it any personality you want.

### Adjust Memory Length
```python
MAX_HISTORY = 20  # Number of messages to remember per user
```

### Add More Web Search Triggers
```python
keywords = [
    "today", "now", "current", "latest", ...
    # Add your own keywords here
]
```

---

## 📁 File Structure

```
telegram-ai-bot/
├── bot.py            # Main bot code
├── requirements.txt  # Python dependencies
├── railway.toml      # Railway deployment config
├── render.yaml       # Render deployment config
├── .env.example      # Environment variable template
├── .gitignore        # Excludes .env from git
└── README.md         # This file
```

---

## 🆓 Costs

| Service | Cost |
|---|---|
| Telegram Bot | Free |
| Gemini 1.5 Flash API | Free (generous limits) |
| Railway hosting | Free tier available |
| Render hosting | Free tier available |
| DuckDuckGo search | Free, no key needed |

**Total cost: $0** to get started.

---

## 💡 Bot Commands

| Command | What it does |
|---|---|
| `/start` | Start fresh, reset memory |
| `/forget` | Clear conversation history |
| `/help` | Show help message |
