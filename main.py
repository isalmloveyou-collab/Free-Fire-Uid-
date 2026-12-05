import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler,
    ContextTypes, ConversationHandler, filters
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = os.getenv("ADMIN_ID", "").strip()
GARENA_SUPPORT_URL = "https://ffsupport.garena.com/hc/en-us"

UID, REGION, ISSUE = range(3)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger("free_fire_recovery_bot")


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📝 Recovery Request জমা দিন", callback_data="submit")],
        [InlineKeyboardButton("🌐 Garena Official Support", url=GARENA_SUPPORT_URL)],
        [InlineKeyboardButton("🔐 নিরাপত্তা ও গোপনীয়তা", callback_data="privacy")]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "🎮 *Free Fire Recovery Assistant*\n\n"
        "হারানো Free Fire অ্যাকাউন্টের সমস্যা সম্পর্কে একটি Support Request "
        "তৈরি করে অ্যাডমিনের কাছে পাঠাতে পারবেন।\n\n"
        "⚠️ শুধু UID দিয়ে অ্যাকাউন্ট ফেরত পাওয়া যায় না। অ্যাকাউন্ট পুনরুদ্ধারের "
        "সিদ্ধান্ত Garena Support নেয়।\n\n"
        "🔒 কখনো Password, OTP, Facebook/Google login code বা recovery code দেবেন না।",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


async def begin_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    await query.message.reply_text(
        "আপনার Free Fire Player UID লিখুন।\n"
        "শুধু UID দিন—কোনো Password বা OTP নয়।"
    )
    return UID


async def privacy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(
        "🔐 *নিরাপত্তা নির্দেশনা*\n\n"
        "এই বট শুধু UID, Region এবং সমস্যার সংক্ষিপ্ত বিবরণ নেয়। "
        "কোনো Password, OTP বা লগইন কোড চাইবে না।\n\n"
        "রিকভারি করার জন্য Garena-এর অফিসিয়াল সাপোর্ট ব্যবহার করুন।",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🌐 Garena Support", url=GARENA_SUPPORT_URL)]
        ])
    )


async def get_uid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = (update.message.text or "").strip()
    if not uid.isdigit() or not 5 <= len(uid) <= 15:
        await update.message.reply_text(
            "UID সঠিক হয়নি। ৫–১৫ সংখ্যার Player UID লিখুন।"
        )
        return UID
    context.user_data["uid"] = uid
    await update.message.reply_text(
        "আপনার অ্যাকাউন্টের Region লিখুন।\nউদাহরণ: Bangladesh"
    )
    return REGION


async def get_region(update: Update, context: ContextTypes.DEFAULT_TYPE):
    region = (update.message.text or "").strip()
    if not region or len(region) > 50:
        await update.message.reply_text("Region ১–৫০ অক্ষরের মধ্যে লিখুন।")
        return REGION
    context.user_data["region"] = region
    await update.message.reply_text(
        "অ্যাকাউন্টে কী সমস্যা হয়েছে সংক্ষেপে লিখুন।\n"
        "উদাহরণ: Facebook account access হারিয়েছি।\n\n"
        "⚠️ Password, OTP বা login code লিখবেন না।"
    )
    return ISSUE


async def get_issue(update: Update, context: ContextTypes.DEFAULT_TYPE):
    issue = (update.message.text or "").strip()
    if len(issue) < 5 or len(issue) > 700:
        await update.message.reply_text(
            "সমস্যাটি ৫–৭০০ অক্ষরের মধ্যে লিখুন। আবার পাঠান।"
        )
        return ISSUE

    user = update.effective_user
    request_text = (
        "🆕 *নতুন Recovery Support Request*\n\n"
        f"👤 নাম: {user.full_name}\n"
        f"🆔 Telegram ID: `{user.id}`\n"
        f"🎮 Free Fire UID: `{context.user_data['uid']}`\n"
        f"🌍 Region: {context.user_data['region']}\n"
        f"📝 সমস্যা: {issue}\n\n"
        "ℹ️ ব্যবহারকারীকে Password/OTP না দিতে সতর্ক করা হয়েছে।"
    )

    delivered = False
    if ADMIN_ID.isdigit():
        try:
            await context.bot.send_message(
                chat_id=int(ADMIN_ID),
                text=request_text,
                parse_mode="Markdown"
            )
            delivered = True
        except Exception:
            logger.exception("Could not forward request to admin")

    if delivered:
        reply = (
            "✅ আপনার Request অ্যাডমিনের কাছে পাঠানো হয়েছে।\n\n"
            "এটি Garena-এর অফিসিয়াল Recovery নয়। অ্যাকাউন্ট ফেরত দেওয়ার "
            "ক্ষমতা শুধু Garena Support-এর।"
        )
    else:
        reply = (
            "⚠️ Request তৈরি হয়েছে, কিন্তু অ্যাডমিনে পাঠানো যায়নি। "
            "বট মালিককে Railway Variables-এ ADMIN_ID সেট করতে হবে।"
        )

    await update.message.reply_text(
        reply,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🌐 Garena Official Support", url=GARENA_SUPPORT_URL)],
            [InlineKeyboardButton("🏠 Main Menu", callback_data="home")]
        ])
    )
    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "রিকভারি Request বাতিল করা হয়েছে। আবার শুরু করতে /start লিখুন。",
        reply_markup=main_menu()
    )
    return ConversationHandler.END


async def home_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    await query.message.reply_text(
        "🎮 *Free Fire Recovery Assistant*\nনিচের মেনু থেকে বেছে নিন।",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


def main():
    if not BOT_TOKEN or ":" not in BOT_TOKEN:
        raise RuntimeError("Railway Variables-এ সঠিক BOT_TOKEN সেট করুন।")

    app = Application.builder().token(BOT_TOKEN).build()

    conversation = ConversationHandler(
        entry_points=[CallbackQueryHandler(begin_request, pattern="^submit$")],
        states={
            UID: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_uid)],
            REGION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_region)],
            ISSUE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_issue)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(conversation)
    app.add_handler(CallbackQueryHandler(privacy, pattern="^privacy$"))
    app.add_handler(CallbackQueryHandler(home_button, pattern="^home$"))

    logger.info("Free Fire Recovery Assistant is running")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
