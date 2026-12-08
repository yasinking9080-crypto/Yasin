import telebot
from google import genai

# ⚠️ توکن ربات تلگرامت (از BotFather)
TELEGRAM_TOKEN = '9241140507:AAEMCDC4pmzRFkyognKBQKlfI7LoEDtatDk'
# ⚠️ کلید جمینای خودت را اینجا بگذار (با AIza شروع می‌شود)
GEMINI_API_KEY = 'AQ.Ab8RN6LydTJibJQwzZ8jgobOGkyDKTyB_PH1nd51VlIUEcPY3g'

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# ساخت کلاینت Gemini
client = genai.Client(api_key=GEMINI_API_KEY)

# تشخیص رنک‌های فارسی و انگلیسی
RANKS = {
    "basic": "Basic", "بیسیک": "Basic",
    "prime": "Prime", "پرایم": "Prime",
    "ace": "Ace", "ایس": "Ace",
    "royal": "Royal", "رویال": "Royal",
    "elite": "Elite", "الیت": "Elite",
    "apex": "Apex", "اپکس": "Apex",
    "eternal": "Eternal", "اترنال": "Eternal"
}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "سلام! اسم کاراکتر و رنک رو بفرست (مثل: ناروتو Basic)")

@bot.message_handler(func=lambda m: True)
def handle(message):
    text = message.text.strip()
    parts = text.split()

    # جدا کردن رنک از اسم
    rank = "Basic"
    if parts and parts[-1].lower() in RANKS:
        rank = RANKS[parts[-1].lower()]
        name = " ".join(parts[:-1])
    else:
        name = text

    if not name:
        return

    try:
        # ارسال به هوش مصنوعی Gemini
        prompt = f"""You are a precise anime database. 
        Rule 1: If the user gives a CHARACTER name (e.g., Naruto, Goku), return the Anime name and the Character name separated by '|'. Example: Naruto | Naruto Uzumaki
        Rule 2: If the user gives an ANIME name (e.g., Dragon Ball, One Piece), return the Anime name for BOTH sides separated by '|'. Example: Dragon Ball | Dragon Ball
        Rule 3: If the user gives a name that is BOTH an anime and a character, prioritize Rule 2 (return the name twice).
        Output ONLY the result with '|', no extra text, no explanation.
        
        Input: {name}"""

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )
        
        answer = response.text.strip()
        answer = answer.replace("`", "").replace("\n", "")
        
        if "|" in answer:
            anime_part, char_part = answer.split("|", 1)
            anime_part = anime_part.strip()
            char_part = char_part.strip()
        else:
            anime_part = "Unknown"
            char_part = answer

        result = f"/Upload {anime_part} | {char_part} | {rank}"

    except Exception as e:
        # نشون دادن خطای دقیق
        result = f"⚠️ خطا در اتصال:\n{str(e)}"

    bot.reply_to(message, result)

print("ربات روشن شد...")
bot.infinity_polling()