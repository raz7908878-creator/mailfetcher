
import os
import asyncio
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
# Import scraping logic
from scraper import get_latest_code_selenium



# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Function to read token from file or env
def get_bot_token():
    # Try environment variable
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if token:
        return token
    
    # Try reading from a local file 'token.txt'
    try:
        with open("token.txt", "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Hello! Send me a TMailor link, and I will fetch the latest verification code for you."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_url = update.message.text.strip()
    
    if "tmailor.com" in user_url:
        status_msg = await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Processing link... please wait."
        )
        
        # Run the scraper in a separate thread to avoid blocking the async event loop
        # simple way using asyncio.to_thread
        code = await asyncio.to_thread(get_latest_code_selenium, user_url)
        
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=status_msg.message_id,
            text=f"Verification Code: {code}"
        )
    else:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="That doesn't look like a valid TMailor link."
        )

if __name__ == '__main__':
    TOKEN = get_bot_token()
    if not TOKEN:
        print("Error: No bot token found. Please set TELEGRAM_BOT_TOKEN env var or create token.txt")
        exit(1)
        
    # Increase timeouts for long-polling and scraping delays
    application = ApplicationBuilder().token(TOKEN).read_timeout(30).write_timeout(30).build()
    
    start_handler = CommandHandler('start', start)
    message_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
    
    application.add_handler(start_handler)
    application.add_handler(message_handler)
    
    print("Bot is running...")
    application.run_polling()
