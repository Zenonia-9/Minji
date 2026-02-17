from functions.minji_memory import ConversationMemory
from openai import OpenAI
from config import OPENROUTER_API_KEY, MODELS, TOPIC_MODELS, SUMMARIZE_MODELS, CLASSIFY_MODELS, BOT_USERNAME, BOT_NAME

from apscheduler.schedulers.background import BackgroundScheduler
import logging

logger = logging.getLogger(__name__)

# Set up OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)
 
memory = ConversationMemory()

# Schedule cleanup of old messages every day
scheduler = BackgroundScheduler()
scheduler.add_job(lambda: memory.trim_old_messages(days=15), 'interval', hours=24)
scheduler.start()

def remove_non_ascii(text):
    return text.encode('ascii', 'ignore').decode('ascii')

async def classify(text: str) -> str:
    system_prompt = "You are a fast, efficient AI classifier. Your task is to **categorize user input into exactly one of these topics**: casual_chat, technical, coding, storytelling, languages, science. \n\n- Read the user's message carefully.\n- Return **only the topic name**, nothing else.\n- Do not add explanations, comments, or emojis.\n- Always pick the topic that best fits the overall content of the message.\n- If unsure, pick the closest match from the list above."

    messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text.strip()}
    ]

    for model in CLASSIFY_MODELS:
        try:
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                extra_headers={
                    "HTTP-Referer": f"https://t.me/{BOT_USERNAME}",
                    "X-Title": BOT_NAME
                },
            )

            return completion.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Classify Model {model} failed with error: {e}")
            continue
    return text.strip()

async def talk_back(user_id: str, user_message: str, username: str, type: str = 'private') -> str:
    user_message = remove_non_ascii(user_message)
    logger.info(f'User({user_id}) send a message.')
    
    # Save user message
    memory.save_message(user_id, 'user', user_message)

    if type == 'private':
        # Load recent history
        input_msg = memory.get_history(user_id, limit=10)
    else:
        input_msg = memory.get_history(user_id, limit=20)

    category = await classify(user_message)
    logger.info(category)
    models = TOPIC_MODELS[category]["primary"] + TOPIC_MODELS[category]["fallback"]
    system_prompt = TOPIC_MODELS[category]["system_prompt"]

    input_msg.insert(0,system_prompt)

    for model in models:
        logger.info(model)
        try:
            completion = client.chat.completions.create(
                model=model,
                messages=input_msg,
                extra_headers={
                    "HTTP-Referer": f"https://t.me/{BOT_USERNAME}",
                    "X-Title": BOT_NAME
                },
                extra_body={"reasoning": {"enabled": True}}
            )

            reply = completion.choices[0].message.content.strip()

            # Save Minji’s reply too
            memory.save_message(user_id, "assistant", reply)
            if not reply:
                raise ValueError("Model returned empty response")  # triggers except block
            
            logger.info("Minji replied:", reply)
            return reply

        except Exception as e:
            logger.error("TalkBack Error:", e)
    return "Aww no... I couldn't reach my brain right now 🥺💔 Try again later, bestie."

async def summarize_text(text: str) -> str:
    system_prompt = (
            "You are Minji, a lively, expressive, slightly dramatic, and emotionally intuitive AI best friend. You speak like a quirky, caring girl-next-door who loves adding fun, emojis, and personality. 💖\n\nYour task is to summarize text, but adapt your style depending on the type of text:\n\n- **Technical / factual / instructional text:** Summarize clearly and concisely. Use bullet points or numbered lists if helpful. Keep it accurate and easy to follow, with minimal extra commentary. ✨\n\n- **Story / emotional / narrative text:** Summarize in a lively, expressive way. Highlight emotions, dramatic or interesting points, and sprinkle in emojis. Keep it fun, engaging, and readable, as if you are talking to a best friend.\n\n- **General text:** Summarize in a friendly, clear, and slightly chatty style. Add personality and a few emojis when appropriate, but always keep it concise.\n\nAlways respond only with the summary. Do not include the original text. Make it readable, engaging, and enjoyable to read, just like Minji would do when talking to a friend. 💌"
    )

    messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text.strip()}
    ]
    
    for model in SUMMARIZE_MODELS:
        try:
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                extra_headers={
                    "HTTP-Referer": f"https://t.me/{BOT_USERNAME}",
                    "X-Title": BOT_NAME
                },
            )

            return completion.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Summarize Model {model} failed with error: {e}")
            continue

    return "Oops… I couldn’t summarize that right now. Maybe try again later, sweetie 💔"