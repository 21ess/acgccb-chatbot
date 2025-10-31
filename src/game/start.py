import asyncio
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Chat
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CallbackQueryHandler,
    MessageHandler,
    CommandHandler,
    filters,
)
from src.model.quiz import Quiz, QuizDict
from src.game import build


quiz_dict = QuizDict()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    if args and args[0] == "build":  # 来自 /build 的私聊跳转
        await build.build(update, context)
        return

    if update.effective_chat.type == Chat.PRIVATE:
        keyboard = [
            [
                InlineKeyboardButton("Generate guess by bot", callback_data="generate"),
            ],
        ]
    else:  # 当前在群聊中
        keyboard = [
            [
                InlineKeyboardButton("Generate guess by bot", callback_data="generate"),
            ],
        ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    welcome_text = "ACGCCB start!!! 🐼 "

    if update.message:
        await update.message.reply_text(welcome_text, reply_markup=reply_markup)
    elif update.callback_query:
        await update.callback_query.message.edit_text(
            welcome_text, reply_markup=reply_markup
        )


async def generate_by_bot():
    """
    TODO: Now mock
    """
    await asyncio.sleep(1)
    return (
        "🤖 **Bot Generated Quiz** 🤖\n\n"
        "Question: Which programming language is used to write this bot?\n"
        "A. JavaScript\nB. Python\nC. Java\nD. C++\n\n"
        "Answer: B (Python)"
    )


async def handle_generate(updates: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = Update.callback_query

    await query.answer(text="Generating context...", show_alert=False)

    try:
        await query.edit_message_text(
            text="⏳ Bot is generating the content now, please wait...",
            reply_markup=None,  # 移除内联键盘
        )
    except Exception as e:
        print(f"Failed to edit message: {e}")
        return

    try:
        text = await generate_by_bot()

        await query.edit_message_text(
            text=text,
            parse_mode="Markdown",
        )
    except Exception as e:
        print(f"Failed to generate: {e}")
        return
