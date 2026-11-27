
import os
import logging

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.error import TelegramError
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

# Bot settings
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 6312933594

# Channel settings
CHANNEL_USERNAME = "@TgTaskOtpDesk_HQ"
CHANNEL_LINK = "https://t.me/TgTaskOtpDesk_HQ"

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)

# Main menu
MAIN_MENU = [
    [KeyboardButton("Sell Account"), KeyboardButton("Balance")],
    [KeyboardButton("Withdrawal"), KeyboardButton("Safety & Terms")],
    [KeyboardButton("Refer & Earn"), KeyboardButton("My History")],
]

KEYBOARD = ReplyKeyboardMarkup(
    MAIN_MENU,
    resize_keyboard=True,
)

# Join buttons
JOIN_KEYBOARD = InlineKeyboardMarkup([
    [
        InlineKeyboardButton(
            "Join Our Channel",
            url=CHANNEL_LINK,
        )
    ],
    [
        InlineKeyboardButton(
            "আমি Join করেছি",
            callback_data="check_join",
        )
    ],
])


# Check channel membership
async def is_user_joined(bot, user_id: int) -> bool:
    member = await bot.get_chat_member(
        chat_id=CHANNEL_USERNAME,
        user_id=user_id,
    )

    if member.status in ("member", "administrator", "creator"):
        return True

    if member.status == "restricted" and member.is_member:
        return True

    return False


# Show join message
async def show_join_message(message) -> None:
    await message.reply_text(
        "OTP-Desk\n\n"
        "আমাদের চ্যানেলে যোগ দিন।\n"
        "বট ব্যবহার করার আগে নিচের চ্যানেলে Join করুন।",
        reply_markup=JOIN_KEYBOARD,
    )


# Show main menu
async def show_main_menu(message, user) -> None:
    welcome = (
        f"Welcome to OTP-Desk!\n\n"
        f"Hello, {user.first_name}!\n"
        f"Your account is ready.\n\n"
        f"Please choose an option below."
    )

    await message.reply_text(
        welcome,
        reply_markup=KEYBOARD,
    )


# Start command
async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:

    if update.effective_user is None or update.effective_message is None:
        return

    try:
        joined = await is_user_joined(
            context.bot,
            update.effective_user.id,
        )

        if joined:
            await show_main_menu(
                update.effective_message,
                update.effective_user,
            )
        else:
            await show_join_message(update.effective_message)

    except TelegramError:
        logger.exception("Channel membership check failed")

        await update.effective_message.reply_text(
            "সদস্যপদ যাচাই করা যাচ্ছে না।\n"
            "বটটি চ্যানেলের Admin আছে কি না এবং "
            "চ্যানেলের Username সঠিক কি না পরীক্ষা করুন।"
        )


# Verify join button
async def check_join(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:

    query = update.callback_query

    if query is None:
        return

    await query.answer()

    try:
        joined = await is_user_joined(
            context.bot,
            query.from_user.id,
        )

        if joined:
            if query.message:
                await show_main_menu(
                    query.message,
                    query.from_user,
                )
        else:
            if query.message:
                await query.message.reply_text(
                    "আপনি এখনো চ্যানেলে Join করেননি।\n"
                    "Join করে আবার Verify করুন।",
                    reply_markup=JOIN_KEYBOARD,
                )

    except TelegramError:
        logger.exception("Membership verification failed")

        if query.message:
            await query.message.reply_text(
                "সদস্যপদ যাচাই করা যাচ্ছে না। "
                "অনুগ্রহ করে পরে আবার চেষ্টা করুন।"
            )


# Main menu handler
async def menu_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:

    if update.effective_user is None or update.effective_message is None:
        return

    try:
        joined = await is_user_joined(
            context.bot,
            update.effective_user.id,
        )

        if not joined:
            await show_join_message(update.effective_message)
            return

    except TelegramError:
        logger.exception("Menu membership check failed")

        await update.effective_message.reply_text(
            "সদস্যপদ যাচাই করা যাচ্ছে না। "
            "অনুগ্রহ করে পরে আবার চেষ্টা করুন।"
        )
        return

    text = update.effective_message.text

    if text == "Sell Account":
        response = (
            "Demo Verification Request\n\n"
            "You can submit a demo request here.\n"
            "Telegram login codes, passwords, and "
            "account sessions are never collected."
        )

    elif text == "Balance":
        response = "Your current balance: $0.00"

    elif text == "Withdrawal":
        response = "Withdrawal requests are not available yet."

    elif text == "Safety & Terms":
        response = (
            "Safety & Terms\n\n"
            "Never share your Telegram login code, "
            "password, or account session."
        )

    elif text == "Refer & Earn":
        response = "The referral system is not available yet."

    elif text == "My History":
        response = "Your transaction history is not available yet."

    else:
        response = "Please choose an option from the menu."

    await update.effective_message.reply_text(
        response,
        reply_markup=KEYBOARD,
    )


# Admin command
async def admin_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:

    if update.effective_user is None or update.effective_message is None:
        return

    if update.effective_user.id != ADMIN_ID:
        await update.effective_message.reply_text(
            "You are not authorized to use this command."
        )
        return

    await update.effective_message.reply_text(
        "Welcome, Admin!\nOTP-Desk admin access is active."
    )


# Start bot
def main() -> None:

    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN is missing. Set it in environment variables."
        )

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_command))

    app.add_handler(
        CallbackQueryHandler(
            check_join,
            pattern="^check_join$",
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            menu_handler,
        )
    )

    logger.info("OTP-Desk bot is starting...")

    app.run_polling()


if __name__ == "__main__":
    main()
