import urllib.parse
import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
)
from news import get_news  


def log_action(action_type, details):
    """Simple console logger with timestamp."""
    time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{time}] [{action_type}] {details}")


def topic_buttons():
    buttons = [
        [InlineKeyboardButton("Breaking News", callback_data="breaking-news")],
        [InlineKeyboardButton("Technology", callback_data="technology")],
        [InlineKeyboardButton("Business", callback_data="business")],
        [InlineKeyboardButton("Sports", callback_data="sports")],
        [InlineKeyboardButton("Health", callback_data="health")],
        [InlineKeyboardButton("Science", callback_data="science")],
        [InlineKeyboardButton("Entertainment", callback_data="entertainment")],
        [InlineKeyboardButton("World", callback_data="world")]
    ]
    return InlineKeyboardMarkup(buttons)


def escape_markdown(text: str) -> str:
    """Escape Markdown special characters."""
    escape_chars = r'\_*[]()~`>#+-=|{}.!'
    return ''.join(f"\\{c}" if c in escape_chars else c for c in text)

async def send_news(update: Update, news_list):
    """Send top 5 news articles."""
    if not news_list:
        await update.message.reply_text("No news found for this query.")
        log_action("BOT", "No news found for query")
        return

    for i, article in enumerate(news_list[:5], 1):
        if isinstance(article, dict):
            title = escape_markdown(article.get("title", "No title"))
            description = escape_markdown(article.get("description", ""))
            url = article.get("url", "")
            image_url = article.get("image")
            caption = f"{i}. *{title}*\n{description}\n[Read more]({url})"
            try:
                if image_url:
                    await update.message.reply_photo(photo=image_url, caption=caption, parse_mode="Markdown")
                    log_action("BOT", f"Sent news with image: {title}")
                else:
                    await update.message.reply_text(caption, parse_mode="Markdown")
                    log_action("BOT", f"Sent news text: {title}")
            except Exception as e:
                await update.message.reply_text(caption, parse_mode="Markdown")
                log_action("ERROR", f"Failed to send image for {title}: {e}")
        else:
            await update.message.reply_text(f"{i}. {escape_markdown(str(article))}", parse_mode="Markdown")
            log_action("BOT", f"Sent simple news text: {article}")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.first_name
    log_action("USER", f"{user} used /start")
    news_list = get_news()
    await update.message.reply_text(
        "👋 Hello! Here are today's breaking news:\n\n"
        "Type anything to search for news, or use /news to see topic buttons."
    )
    log_action("BOT", "Sent welcome message and breaking news")
    await send_news(update, news_list)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.first_name
    log_action("USER", f"{user} used /help")
    help_text = (
        "🤖 *Available Commands:*\n\n"
        "/start - Start the bot\n"
        "/help - Show this help\n"
        "/news - Show topic buttons\n"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")
    log_action("BOT", "Displayed help text")

async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.first_name
    log_action("USER", f"{user} used /news")
    await update.message.reply_text(
        "Choose a topic to get news:",
        reply_markup=topic_buttons()
    )
    log_action("BOT", "Displayed topic buttons")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user.first_name
    topic = query.data
    log_action("USER", f"{user} clicked button: {topic}")
    await query.answer()
    news_list = get_news(topic=topic)
    log_action("BOT", f"Fetched news for topic: {topic}")
    await query.edit_message_text(f"📰 News for *{escape_markdown(topic.replace('-', ' ').title())}*:", parse_mode="Markdown")
    await send_news(update, news_list)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text.strip()
    user = update.effective_user.first_name
    log_action("USER", f"{user} typed: {user_input}")

    topics = ["breaking-news","technology","sports","business","health","science","entertainment","world"]
    matched_topic = None

    for topic in topics:
        if topic in user_input.lower():
            matched_topic = topic
            break

    if matched_topic:
        log_action("BOT", f"Detected topic: {matched_topic}")
        news_list = get_news(topic=matched_topic)
    else:
        query = urllib.parse.quote(user_input)
        log_action("BOT", f"Searching news for custom query: {query}")
        news_list = get_news(q=query)

    await send_news(update, news_list)


app = ApplicationBuilder().token("Your_Bot_Token").build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("news", news_command))
app.add_handler(CallbackQueryHandler(button_callback))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

log_action("BOT", "Bot is starting...")
print("Bot running...")
app.run_polling()
