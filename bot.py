import logging
import os
from dotenv import load_dotenv
from google import genai
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.7-flash")

client = genai.Client(api_key=GEMINI_API_KEY)
MAX_TG_LEN = 4000


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Salom! Menga xabar yozing, Gemini javob qaytaradi.\n"
        "Xotirani tozalash uchun /reset buyrug'ini yuboring."
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("history", None)
    await update.message.reply_text("Suhbat tarixi tozalandi.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    user_text = update.message.text
    history: list[dict] = context.user_data.setdefault("history", [])
    history.append({"role": "user", "parts": [{"text": user_text}]})
    # Oxirgi 12 ta xabarni saqlash (token tejash uchun)
    trimmed_history = history[-12:]

    await update.message.chat.send_action("typing")

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=trimmed_history,
        )
        reply = (response.text or "Javob qaytmadi.").strip()
        history.append({"role": "model", "parts": [{"text": reply}]})
        context.user_data["history"] = history[-12:]
    except Exception as exc:
        logger.exception("Gemini xatosi: %s", exc)
        history.pop()
        await update.message.reply_text("Xatolik yuz berdi. Keyinroq urinib ko'ring.")
        return

    for i in range(0, len(reply), MAX_TG_LEN):
        await update.message.reply_text(reply[i : i + MAX_TG_LEN])


def main() -> None:
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
