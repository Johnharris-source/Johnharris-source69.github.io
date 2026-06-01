import asyncio
import json
import os
from datetime import time
import httpx
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, ConversationHandler

TOKEN = "8323693971:AAEduthS2b03hHOVDHgAtCcG5R3UJT6jxq0"
USERS_FILE = "users.json"
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1:8b"
GENDER = 0

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE) as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

async def get_compliment(gender):
    if gender == "female":
        prompt = "Напиши один романтичный и тёплый комплимент девушке на русском языке. Нежный, душевный, приятный. Только сам комплимент, без лишних слов."
    else:
        prompt = "Напиши один романтичный и тёплый комплимент парню на русском языке. Нежный, душевный, приятный. Только сам комплимент, без лишних слов."
    
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(OLLAMA_URL, json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        })
        return r.json()["response"].strip()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["👩 Девушка", "👨 Парень"]]
    await update.message.reply_text(
        "Привет! Я буду присылать тебе комплименты каждый день в 6:00 💌\nДля начала скажи кто ты:",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    )
    return GENDER

async def save_gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    text = update.message.text
    users = load_users()
    
    if "Девушка" in text:
        users[user_id] = "female"
        await update.message.reply_text("Отлично! Жди комплиментов каждый день в 6:00 🌸", reply_markup=ReplyKeyboardRemove())
    else:
        users[user_id] = "male"
        await update.message.reply_text("Отлично! Жди комплиментов каждый день в 6:00 💪", reply_markup=ReplyKeyboardRemove())
    
    save_users(users)
    return ConversationHandler.END

async def test_compliment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    users = load_users()
    gender = users.get(user_id, "female")
    await update.message.reply_text("Генерирую комплимент... 🤔")
    compliment = await get_compliment(gender)
    await update.message.reply_text(compliment)

async def send_compliments(context: ContextTypes.DEFAULT_TYPE):
    users = load_users()
    for user_id, gender in users.items():
        try:
            compliment = await get_compliment(gender)
            await context.bot.send_message(chat_id=int(user_id), text=compliment)
        except Exception as e:
            print(f"Не удалось отправить {user_id}: {e}")

def main():
    app = Application.builder().token(TOKEN).build()
    
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, save_gender)]},
        fallbacks=[]
    )
    
    app.add_handler(conv)
    app.add_handler(CommandHandler("test", test_compliment))
    app.job_queue.run_daily(
    send_compliments,
    time=time(3, 0),
    job_kwargs={"misfire_grace_time": 600}
)
    
    print("Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()
