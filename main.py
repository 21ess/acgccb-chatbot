import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    CallbackQueryHandler,
)
from src.model.quiz import Quiz, QuizDict
from src.game import start, build

quiz_dict = QuizDict()


async def help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """help"""


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Echo the user message."""
    chat = update.effective_chat
    user = update.effective_user
    text = update.message.text
    print(f"[{chat.title}] {user.username}: {text}")
    await update.message.reply_text(f"收到：{text}")


def main() -> None:
    """
    Start Bot
    tag_guess:
    """
    # configure of bot
    load_dotenv()  # load .env 文件
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    print(BOT_TOKEN)
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .http_version("1.1")
        .pool_timeout(20.0)
        .get_updates_connection_pool_size(100)
        .build()
    )

    app.add_handler(CommandHandler("start", start.start))
    # app.add_handler(CommandHandler("build", build.build))
    app.add_handler(build.QUIZ_BUILD_HANDLER)
    app.add_handler(CallbackQueryHandler(start.handle_generate, pattern="^generate$"))
    # app.add_handler(CommandHandler("help", help))
    # app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    # app.add_handler(CommandHandler("game:tag", callback=None))  # Placeholder for tag_guess handler

    print("Bot running")
    app.run_polling()


if __name__ == "__main__":
    main()
