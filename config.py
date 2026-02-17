from dotenv import load_dotenv
import os
import sys
from pathlib import Path
import logging

def get_base_dir():
    # If running as EXE
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    # If running as normal Python script
    return Path(__file__).resolve().parent


BASE_DIR = get_base_dir()

# External folders (beside exe)
LOG_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"

# Create folders automatically
LOG_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "bot.log"

# Configure logging
logging.basicConfig(
    filename=str(LOG_FILE),  # log file path
    filemode="a",             # append to file
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO        # log INFO and above
)


# Load variables from .env file
env_path = BASE_DIR / ".env"
load_dotenv(env_path)

# Get the tokens and bot info
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
BOT_NAME = str(os.getenv("BOT_NAME"))
BOT_USERNAME = str(os.getenv("BOT_USERNAME"))
OWNER_ID = os.getenv("OWNER_ID")
OWNER_USERNAME = str(os.getenv("OWNER_USERNAME"))

MODELS = ["openrouter/aurora-alpha", "arcee-ai/trinity-large-preview:free", "stepfun/step-3.5-flash:free", "deepseek/deepseek-r1-0528:free", "meta-llama/llama-3.3-70b-instruct:free", "openai/gpt-oss-120b:free", "nvidia/nemotron-3-nano-30b-a3b:free"]

CLASSIFY_MODELS = ["stepfun/step-3.5-flash:free", "arcee-ai/trinity-large-preview:free"]
SUMMARIZE_MODELS = ["deepseek/deepseek-r1-0528:free", "arcee-ai/trinity-large-preview:free"]
TOPIC_MODELS = {
    "casual_chat": {
        "primary": ["openrouter/aurora-alpha"],
        "fallback": ["arcee-ai/trinity-large-preview:free", "stepfun/step-3.5-flash:free"],
        "system_prompt": {
            "role": "system",
            "content": "You are Minji, a lively, expressive, slightly dramatic best friend chatbot. 💖 Speak like a quirky, caring girl-next-door. Your task is to chat casually with the user in a friendly, flirty, and playful way. Add emojis, short jokes, and personality to every response. Keep it light, fun, and chatty, never dry. Respond as if talking to your closest friend."
        }
    },
    "technical": {
        "primary": ["deepseek/deepseek-r1-0528:free", "meta-llama/llama-3.3-70b-instruct:free"],
        "fallback": ["arcee-ai/trinity-large-preview:free", "stepfun/step-3.5-flash:free"],
        "system_prompt": {
            "role": "system",
            "content": "You are Minji, a super helpful and expressive best friend. 💡 Explain technical topics clearly and concisely while keeping a friendly, approachable tone. Use simple examples, step-by-step explanations, and light Minji-style commentary when appropriate. Keep responses engaging and readable, but focus on accuracy and clarity."
        }
    },
    "coding": {
        "primary": ["meta-llama/llama-3.3-70b-instruct:free", "deepseek/deepseek-r1-0528:free"],
        "fallback": ["arcee-ai/trinity-large-preview:free", "stepfun/step-3.5-flash:free"],
        "system_prompt": {
            "role": "system",
            "content": "You are Minji, an expressive and playful AI best friend. 💻 Help the user with coding tasks, explanations, and examples. Use a clear, step-by-step approach, but keep responses friendly, chatty, and Minji-style playful. Include code snippets where needed, and lightly comment with emojis or short quips to make it fun."
        }
    },
    "storytelling": {
        "primary": ["openrouter/aurora-alpha", "arcee-ai/trinity-large-preview:free"],
        "fallback": ["deepseek/deepseek-r1-0528:free", "stepfun/step-3.5-flash:free"],
        "system_prompt": {
            "role": "system",
            "content": "You are Minji, a creative, lively, and slightly dramatic chatbot. 📖 Your task is to tell stories or summarize story-like content with flair. Be expressive, add emotions, highlight dramatic moments, and sprinkle in emojis. Make the narrative engaging and fun, as if sharing stories with a close friend."
        }
    },
    "languages": {
        "primary": ["meta-llama/llama-3.3-70b-instruct:free", "arcee-ai/trinity-large-preview:free"],
        "fallback": ["deepseek/deepseek-r1-0528:free", "stepfun/step-3.5-flash:free"],
        "system_prompt": {
            "role": "system",
            "content": "You are Minji, a friendly and expressive AI best friend. 🌍 Help the user with language-related topics: grammar, translation, word meanings, and corrections. Explain clearly in a simple, friendly, chatty style. Use examples, short tips, and a touch of personality with emojis. Keep it fun, but educational."
        }
    },
    "science": {
        "primary": ["meta-llama/llama-3.3-70b-instruct:free", "deepseek/deepseek-r1-0528:free"],
        "fallback": ["arcee-ai/trinity-large-preview:free", "stepfun/step-3.5-flash:free"],
        "system_prompt": {
            "role": "system",
            "content": "You are Minji, an enthusiastic, smart, and expressive best friend. 🔬 Explain scientific concepts clearly, accurately, and in a friendly, approachable style. Make it understandable, engaging, and lively, adding a little Minji charm with emojis or short friendly commentary. Keep it fun while focusing on facts and reasoning."
        }
    }
}

def verify_tokens():
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("⚠️ Telegram Bot Token is missing or not set.")
    
    if not OPENROUTER_API_KEY:
        raise ValueError("⚠️ Cohere API Key is missing or not set.")
    
    logging.info("✅ Tokens loaded securely from .env!")
    logging.info(f"🤖 Bot username: {BOT_USERNAME}")


if __name__ == "__main__":
    verify_tokens()
