# AI Personal Assistant Telegram Bot

A production-ready multilingual AI assistant bot powered by Claude (claude-sonnet-4-6) and built with aiogram 3.

## Features

- 🌍 Multilingual — responds in Uzbek, Russian, or English automatically
- 💬 Conversation memory — remembers last 20 messages per user
- ⏱ Rate limiting — max 20 messages per hour per user
- 📊 User stats — message count, membership date, hourly quota
- 🛡 Admin commands — stats dashboard and broadcast messaging
- ⚡ Fully async — built with aiogram 3 and aiosqlite

## Bot Commands

| Command | Description |
|---|---|
| `/start` | Start the bot and see the main menu |
| `/help` | Show help and command list |
| `/stats` | View your personal statistics |
| `/clear` | Clear your conversation history |
| `/admin_stats` | (Admin) View global bot statistics |
| `/broadcast <msg>` | (Admin) Send a message to all users |

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd telegram-ai-bot
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ADMIN_ID=your_telegram_user_id_here
DATABASE_PATH=./data/bot.db
MAX_MESSAGES_PER_HOUR=20
MAX_HISTORY_LENGTH=20
```

### 4. Run the bot

```bash
python main.py
```

## Getting Your Credentials

### Telegram Bot Token
1. Open Telegram and search for **@BotFather**
2. Send `/newbot` and follow the instructions
3. Copy the token provided at the end

### Anthropic API Key
1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Sign in or create an account
3. Navigate to **API Keys** and create a new key

### Your Telegram User ID
1. Search for **@userinfobot** on Telegram
2. Send `/start` — it will reply with your user ID

## Project Structure

```
telegram-ai-bot/
├── main.py                    # Entry point, bot setup
├── config.py                  # Settings from .env
├── database/
│   ├── db.py                  # DB connection & schema init
│   └── models.py              # Data classes
├── handlers/
│   ├── start.py               # /start, /help, inline buttons
│   ├── chat.py                # Main AI chat handler
│   └── admin.py               # Admin commands
├── services/
│   ├── claude_service.py      # Anthropic API wrapper
│   └── user_service.py        # User/message DB operations
├── middlewares/
│   └── throttling.py          # Per-user rate limiting
└── utils/
    └── helpers.py             # Text splitting, formatting
```
# telegram-bot1
