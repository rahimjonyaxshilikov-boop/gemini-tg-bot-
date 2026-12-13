import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

from config import OUT_DIR, TELEGRAM_BOT_TOKEN
from memory import MemoryStore
from router import generate_reply, provider_status
from tools.media_hooks import generate_image_hf
from tools.office_docs import make_docx, make_pptx, make_xlsx

logging.basicConfig(level=logging.INFO)
store = MemoryStore("bot_memory.db")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Buyruqlar:\n"
        "/status — API holati\n"
        "/reset — xotirani tozalash\n"
        "/doc <sarlavha | matn> — .docx\n"
        "/sheet <a,b;1,2> — .xlsx\n"
        "/slides <mavzu> — .pptx\n"
        "/img <prompt> — rasm (HF)\n"
        "Oddiy matn — Gemini → Groq → OpenRouter"
    )


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = provider_status()
    txt = "\n".join(f"{k}: {'OK' if v else 'YOQ'}" for k, v in st.items())
    await update.message.reply_text(txt)


async def reset_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    store.clear(update.effective_user.id)
    await update.message.reply_text("Xotira tozalandi.")


async def doc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = " ".join(context.args)
    title, _, body = raw.partition("|")
    path = make_docx(title.strip() or "Hujjat", body.strip() or "Matn", OUT_DIR)
    await update.message.reply_document(path.open("rb"), filename=path.name)


async def sheet_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = " ".join(context.args)
    parts = [p.strip().split(",") for p in raw.split(";") if p.strip()]
    headers = parts[0] if parts else ["Ustun1", "Ustun2"]
    rows = parts[1:] if len(parts) > 1 else []
    path = make_xlsx(headers, rows, OUT_DIR)
    await update.message.reply_document(path.open("rb"), filename=path.name)


async def slides_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    topic = " ".join(context.args) or "Taqdimot"
    reply, _ = await generate_reply([{"role": "user", "content": f"3 ta slayd uchun qisqa tezis yoz: {topic}"}])
    slides = [(f"Slayd {i+1}", part.strip()) for i, part in enumerate(reply.split("\n\n")[:3])]
    path = make_pptx(topic, slides or [("Kirish", reply)], OUT_DIR)
    await update.message.reply_document(path.open("rb"), filename=path.name)


async def img_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    prompt = " ".join(context.args)
    if not prompt:
        await update.message.reply_text("Ishlatish: /img cyberpunk city")
        return
    await update.message.chat.send_action("upload_photo")
    path = await generate_image_hf(prompt, OUT_DIR)
    if not path:
        await update.message.reply_text("HF_TOKEN sozlanmagan.")
        return
    await update.message.reply_photo(path.open("rb"))


async def chat_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    uid = update.effective_user.id
    text = update.message.text
    store.add(uid, "user", text)
    history = store.history(uid, limit=12)
    await update.message.chat.send_action("typing")
    try:
        reply, used = await generate_reply(history)
    except Exception as e:
        await update.message.reply_text(f"Xato: {e}")
        return
    store.add(uid, "assistant", reply)
    for i in range(0, len(reply), 4000):
        await update.message.reply_text(reply[i : i + 4000])


def main() -> None:
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("reset", reset_cmd))
    app.add_handler(CommandHandler("doc", doc_cmd))
    app.add_handler(CommandHandler("sheet", sheet_cmd))
    app.add_handler(CommandHandler("slides", slides_cmd))
    app.add_handler(CommandHandler("img", img_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_handler))
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
