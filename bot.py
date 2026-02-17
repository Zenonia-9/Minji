from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler,filters, ContextTypes
from config import TELEGRAM_BOT_TOKEN, BOT_USERNAME, verify_tokens, LOG_FILE 
from features.manager import Manager, split_text
from features.AI import talk_back, summarize_text
import logging

logger = logging.getLogger(__name__)

manager = Manager()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    manager.upsert_user(user.id, user.username, user.full_name)

    await update.message.reply_text(
        f"Hey {user.first_name} 💖 I'm *Minji*, your adorable assistant powered by Cohere AI and your bestie, Set Yoak Lay🐙✨\nYou can chat with me, get text summaries, or just vibe. Try typing something or use /help to see what I can do for you!"
    )
    logger.info(f'User({user.id}) in ({update.message.chat.type}) is sending /start.')

async def help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    manager.upsert_user(user.id, user.username, user.full_name)
    await update.message.reply_text(
        """Here's what I can do for you right now 🌟:

        /start – Greet me~ I’ll tell you what I can do for you 💌  
        /help – Yep, this very message! I gotchu 🫶  
        /summarize [text] – I’ll shrink big texts into short, sweet summaries ✂️📝  
        (or just reply to a message with /summarize!)
        /adminrequest - If you wanna talk with me, you have to send this.

    More features coming soon… maybe even spicy ones 👀 Stay tuned 💕
    """)
    logger.info(f'User({update.effective_user.id}) in ({update.message.chat.type}) is sending /help.')

async def summarize_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    manager.upsert_user(user.id, user.username, user.full_name)

    logger.info(f'User({user.id}) request to summrize.')
    await update.message.chat.send_action(action="typing")

    if update.message.reply_to_message:
        # Case 1: User replied to a message
        original_text = update.message.reply_to_message.text
    else:
        # Case 2: User passed the text directly
        args = context.args
        if not args:
            logger.info('Permission denied!')
            await update.message.reply_text("Please either reply to a message or add the text like:\n/summarize your text here", parse_mode="Markdown")
            return
        original_text = " ".join(args)

    await update.message.reply_text("🔍 Summarizing, please wait...")
    
    summary = await summarize_text(original_text)

    logger.info('Bot replied!')
    await update.message.reply_text(f"📚 Summary:\n{summary}")

async def welcome_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for new_user in update.message.new_chat_members:
        user_id = str(new_user.id)
        username = new_user.username
        name = new_user.full_name

        logger.info(user_id == str(context.bot.id))
        logger.info(f'({user_id}) : ({str(context.bot.id)})')

        if user_id == str(context.bot.id):
            await context.bot.send_message(update.effective_chat.id, 
                'Hey everyone~ 👋'
                "I'm Minji, just joined the group 🩵 "
                "Hope we get along well!"

                "If you need me, just call~ I'm always here for a chat 🤖💬")
        else:
            manager.upsert_user(user_id, username, name)

            logger.info("New Member joined.")
            await update.message.reply_text(
                f"🌸 Welcome to the chaos, {name}! I'm Minji, your sassy guide 💅 "
                "Feel free to ask anything or just vibe with me. Let's make this group ✨fabulous✨!"
            )

async def goodbye_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.left_chat_member:
        name = update.message.left_chat_member.full_name
        user_id = update.message.left_chat_member.id

        manager.remove_user(user_id)
        
        logger.info(f'{name} left the chat.')
        await update.message.reply_text(
            f"😭 {name} just left the chat... Should we write a sad ballad or throw confetti in denial? 💔"
        )

# Responds
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_type: str = update.message.chat.type

    user = update.effective_user

    user_id = str(user.id)
    full_name = user.full_name
    text: str = update.message.text
    
    manager.upsert_user(user_id, user.username, full_name)
    await update.message.chat.send_action(action="typing")
    if message_type in ["group", "supergroup"]:
        if BOT_USERNAME in text:
            new_text = text.replace(BOT_USERNAME, '').strip()
            logger.info(new_text)
            if manager.is_admin(update.effective_user.id):
                response = await talk_back(str(update.effective_chat.id), new_text, full_name)
            else:
                response = f"Sorry {update.effective_user.full_name}, but I only talk with my besties😔. But if you want to be my besties... try sending me an /adminrequest 💌"
        else:
            return
    else:
        if manager.is_admin(update.message.chat.id):
            response = await talk_back(user_id, text, full_name)
        else:
            response: str = (
            f"👀 Oh? Who dis?\n\n"
            f"Sorry {update.effective_user.first_name}, but I only open my heart to my besties 💅💖\n"
            f"Buuut~ if you think you belong in the elite circle... try sending me an /adminrequest 💌✨\n"
            f"Impress me 😘")
    
    if len(response) > 4000:
        logger.info("Reply too long, splliting into chunks")

    for chunk in split_text(response):
        try:
            await update.message.reply_text(chunk, parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")  

async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f'Update {update} caused error {context.error}')

# === Main app ===
def main():
    verify_tokens()

    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    # Add command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(CommandHandler("summarize", summarize_command))
    app.add_handler(CommandHandler("adminrequest", manager.admin_request))
    app.add_handler(CallbackQueryHandler(manager.handle_admin_response, pattern="^(approve|reject):"))
    app.add_handler(CommandHandler("removeadmin", manager.remove_admin_command))
    app.add_handler(CallbackQueryHandler(manager.handle_remove_admin, pattern="^removeadmin:"))

    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_user))
    app.add_handler(MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, goodbye_user))
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    app.add_error_handler(error)
    
    print("🤖 MinjiBot is running... waiting for messages 💌")
    logger.info("🤖 MinjiBot is running... waiting for messages 💌")
    
    app.run_polling(poll_interval=5)

# === Run the bot ===
if __name__ == "__main__":
    main()
