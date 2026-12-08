import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from google import genai

# برای تست روی گوشی، توکن را اینجا بگذار
BOT_TOKEN = "9241140507:AAEMCDC4pmzRFkyognKBQKlfI7LoEDtatDk"
GEMINI_API_KEY = "AQ.Ab8RN6IMr2VXUk-_q06llduIGx9scyPnj2isayH10ZQVTLC9xg"

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

VALID_RANKS = ["Basic", "Prime", "Ace", "Royal", "Elite", "Apex"]

def clean(text: str) -> str:
    return text.strip()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! من ربات ثبت کاراکتر هستم.\n\n"
        "فرمت صحیح:\n"
        "/Upload اسم_انیمه | اسم_کاراکتر | رنک\n\n"
        f"رنک‌های مجاز: {', '.join(VALID_RANKS)}"
    )

async def upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ اطلاعات وارد نشده.")
        return

    full_text = " ".join(context.args)
    parts = [clean(p) for p in full_text.split("|")]

    if len(parts) != 3:
        await update.message.reply_text(
            "❌ فرمت اشتباه است. باید دقیقاً ۳ بخش باشد:\n"
            "اسم_انیمه | اسم_کاراکتر | رنک"
        )
        return

    anime_name, character_name, rank = parts

    if not anime_name or not character_name or not rank:
        await update.message.reply_text("❌ هیچ‌کدام از بخش‌ها نباید خالی باشند.")
        return

    rank_map = {r.lower(): r for r in VALID_RANKS}
    if rank.lower() not in rank_map:
        await update.message.reply_text(
            f"❌ رنک «{rank}» معتبر نیست.\n"
            f"رنک‌های مجاز: {', '.join(VALID_RANKS)}"
        )
        return

    rank = rank_map[rank.lower()]

    await update.message.reply_text(
        f"✅ ثبت شد:\n"
        f"📺 انیمه: {anime_name}\n"
        f"👤 کاراکتر: {character_name}\n"
        f"🏆 رنک: {rank}"
    )

async def ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not client:
        await update.message.reply_text("❌ کلید Gemini تنظیم نشده است.")
        return

    if not context.args:
        await update.message.reply_text("❌ سوال را بنویس. مثال:\n/ask Rudeus از کدام انیمه است؟")
        return

    question = " ".join(context.args)
    await update.message.reply_text("🤔 در حال فکر کردن...")

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=question
        )
        await update.message.reply_text(response.text)
    except Exception as e:
        await update.message.reply_text(f"❌ خطا در ارتباط با Gemini:\n{e}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("Upload", upload))
    app.add_handler(CommandHandler("ask", ask))
    print("ربات در حال اجراست...")
    app.run_polling()