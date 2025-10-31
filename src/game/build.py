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

quiz_dict = QuizDict()


async def build(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Build guess by user. Only support building in private chat
    通过按钮触发，支持群组引导，私聊自动开始 Conversation 构建流程
    """
    if update.effective_chat.type != Chat.PRIVATE:
        # 非私聊
        text = "Please build in private chat"
        keyboard = [
            [
                InlineKeyboardButton(
                    "Goto private chat",
                    url=f"tg://resolve?domain=CapDragBot&start=build",
                )
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(text, reply_markup=reply_markup)
        return ConversationHandler.END

    # 私聊
    context.user_data["current_quiz"] = Quiz(
        update.effective_chat.id, update.effective_user.id
    )
    await update.message.reply_text(
        'Let\'s build a new quiz! \n\n🐼 请输入你的问题描述（以 "quiz:"开头）。'
    )
    return QUIZ


async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text
    if not text.lower().startswith("quiz:"):
        await update.message.reply_text(
            "❌ 格式错误！请以 <code>quiz:</code> 开头.",
            parse_mode="HTML",
        )
        return QUIZ

    quiz_text = text[5:].strip()
    if not quiz_text:
        await update.message.reply_text(
            "❌ 描述不能为空！请重新输入.",
        )
        return QUIZ

    quiz: Quiz = context.user_data["current_quiz"]
    quiz.description = quiz_text
    await update.message.reply_text(
        f"📜 描述已保存!\n\n 🖼️ 请发送与描述相关的图片(可选 /skip_pic 跳过)。"
    )
    return PICTURE


async def picture(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    photo_id = update.message.photo[-1].file_id
    quiz: Quiz = context.user_data["current_quiz"]
    quiz.photo_id = photo_id
    await update.message.reply_text(
        '✅ 图片已保存!\n\n 🏷️ 请提供相关标签，以 spaces/;/, 分开(如： "运动 恋爱" "黑长直,腹黑")(可选 /skip_tag 跳过)。'
    )
    return TAG


async def skip_picture(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "⚠️ 图片已跳过!\n\n 🏷️ 请提供相关标签(可选 /skip_tag 跳过)。"
    )
    return TAG


async def picture_wrong(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("❌ 格式错误! 请提供图片。")
    return PICTURE


async def tag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()

    tags = re.split(r"[,;\s]+", text)
    tags = [tag.strip() for tag in tags if tag.strip()]
    tags = list(set(tags))

    if not tags:
        await update.message.reply_text("❌ 未检测到有效标签，请重新输入")
        return TAG

    quiz: Quiz = context.user_data["current_quiz"]
    quiz.tags = tags
    await update.message.reply_text(
        f"🔖 已保存标签：{', '.join(tags)}\n\n" "💡 请输入答案（必须）："
    )
    return ANSWER


async def skip_tag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["tags"] = []
    await update.message.reply_text("⚠️ 标签已跳过。\n\n" "💡 请输入答案（必须）：")
    return ANSWER


async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    answer_text = update.message.text.strip()
    quiz: Quiz = context.user_data["current_quiz"]
    quiz.answer = answer_text
    if not quiz.is_completed():
        return ConversationHandler.END

    return await finish_build(update, context)


async def finish_build(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    quiz: Quiz = context.user_data.pop("current_quiz")
    id = await quiz_dict.get(quiz.chat_id)
    if not id:
        await quiz_dict.set(quiz.chat_id, quiz)
    else:
        await quiz_dict.update_quiz(id, **quiz.__dict__)

    await update.message.reply_text(f"✅ 创建成功。内容为{quiz}")
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if "current_quiz" in context.user_data:
        context.user_data.pop("current_quiz")
    await update.message.reply_text(
        "🤖 Quiz building cancelled. You can start again anytime with /build."
    )
    return ConversationHandler.END


QUIZ, PICTURE, TAG, ANSWER, FINISH = range(5)

QUIZ_BUILD_HANDLER = ConversationHandler(
    entry_points=[CommandHandler("build", build)],
    states={
        QUIZ: [MessageHandler(filters.TEXT & ~filters.COMMAND, quiz)],
        PICTURE: [
            MessageHandler(filters.PHOTO, picture),
            CommandHandler("skip_pic", skip_picture),
            MessageHandler(filters.TEXT, picture_wrong),
        ],
        TAG: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, tag),
            CommandHandler("skip_tag", skip_tag),
        ],
        ANSWER: [MessageHandler(filters.TEXT & ~filters.COMMAND, answer)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
)
