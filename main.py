import logging
from itertools import count

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

# =========================
# 🔥 حط بياناتك هنا
# =========================
BOT_TOKEN = 8744346924:AAH9Au1474lLqFC_Pz0UlQT0ttZd3AfCKGQ
ADMIN_ID = 8600566286

CHANNEL_USERNAME = "@Ma3Ba3dNkbar"
GROUP_USERNAME = "@Ma3Ba3dNkbar1"

# =========================

pending_requests = {}
counter = count(1)


def join_msg():
    return (
        "📢 اشترك أولاً:\n"
        f"{CHANNEL_USERNAME}\n"
        f"{GROUP_USERNAME}\n\n"
        "وبعدها ابعت /verify"
    )


async def check_join(bot, user_id):
    try:
        c = await bot.get_chat_member(CHANNEL_USERNAME, user_id)
        g = await bot.get_chat_member(GROUP_USERNAME, user_id)

        return c.status not in ("left", "kicked") and g.status not in ("left", "kicked")
    except:
        return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok = await check_join(context.bot, update.effective_user.id)

    if not ok:
        await update.message.reply_text(join_msg())
        return

    context.user_data["step"] = "link"
    await update.message.reply_text("ابعت رابط الفيديو 🔗")


async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok = await check_join(context.bot, update.effective_user.id)

    if not ok:
        await update.message.reply_text(join_msg())
        return

    context.user_data["step"] = "link"
    await update.message.reply_text("تمام ✅ ابعت رابط الفيديو")


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step")

    if step == "link":
        context.user_data["link"] = update.message.text
        context.user_data["step"] = "type"
        await update.message.reply_text("ابعت نوع المحتوى 🎯")
        return

    if step == "type":
        req_id = next(counter)

        pending_requests[req_id] = {
            "user_id": update.effective_user.id,
            "link": context.user_data["link"],
            "type": update.message.text,
        }

        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ قبول", callback_data=f"ok:{req_id}"),
                InlineKeyboardButton("❌ رفض", callback_data=f"no:{req_id}")
            ]
        ])

        await context.bot.send_message(
            ADMIN_ID,
            f"📌 طلب جديد #{req_id}\n\n"
            f"🔗 {pending_requests[req_id]['link']}\n"
            f"🎯 {pending_requests[req_id]['type']}",
            reply_markup=keyboard
        )

        await update.message.reply_text("⏳ تم إرسال طلبك")
        context.user_data.clear()


async def callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    if update.effective_user.id != ADMIN_ID:
        return

    action, rid = q.data.split(":")
    rid = int(rid)

    req = pending_requests.get(rid)
    if not req:
        return

    text = (
        f"🔥 منشور جديد\n\n"
        f"🎯 {req['type']}\n\n"
        f"🔗 {req['link']}"
    )

    if action == "ok":
        await context.bot.send_message(CHANNEL_USERNAME, text)
        await context.bot.send_message(GROUP_USERNAME, text)
        await q.edit_message_text("تم القبول والنشر ✅")

    else:
        await context.bot.send_message(req["user_id"], "❌ تم الرفض")
        await q.edit_message_text("تم الرفض ❌")

    pending_requests.pop(rid, None)


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("verify", verify))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    app.add_handler(CallbackQueryHandler(callback))

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()