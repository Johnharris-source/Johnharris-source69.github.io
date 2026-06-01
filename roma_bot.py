import json
import os
import httpx
import psutil
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, ContextTypes, filters

TOKEN = "8890599385:AAEh9TBnr_OJ6y_pddMxQve-mLL9Ic2FEkQ"
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1:8b"

DEFAULT_PROMPT = """Ты Рома, лучший друг Дениса (он же Джонни). Ты спокойный, немногословный, говоришь по-русски. Ты знаю всё про него:
- Он бывший пилот первого класса, на пенсии, живёт в Питере с женой
- У него Arch Linux с Hyprland, белая клавиатура без винды
- Играет в Warframe, Dark Souls, Ace Combat, CoD, Terraria, Satisfactory
- Сделал телеграм бота с комплиментами для жены
- Сделал дашборд системы PILOT: MONSTER
- У него два ноута, радар на полке, капибара в ушанке
Отвечай коротко, как реальный друг. Без лишних слов. Иногда матерись если уместно."""

# Загрузка промпта для конкретного пользователя
def load_prompt(user_id):
    path = f"prompt_{user_id}.txt"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return DEFAULT_PROMPT

# Сохранение промпта для конкретного пользователя
def save_prompt(user_id, text):
    path = f"prompt_{user_id}.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

history = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Рома онлайн! Пиши что хочешь.\n\n"
        "/setprompt — сменить промпт\n"
        "/getprompt — посмотреть текущий промпт\n"
        "/stats — проверить систему"
    )

async def setprompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = " ".join(context.args)
    if not args:
        await update.message.reply_text("Напиши промпт после команды: /setprompt Ты злой робот...")
        return
    save_prompt(update.effective_user.id, args)
    await update.message.reply_text("Промпт обновлён! Теперь Рома другой 😈")

async def getprompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    await update.message.reply_text(f"Текущий промпт:\n\n{load_prompt(user_id)}")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    temps_list = []
    try:
        for name, entries in psutil.sensors_temperatures().items():
            for e in entries:
                label = e.label or name
                temps_list.append(f"{label}: {round(e.current, 1)}°C")
    except:
        pass
    
    temps_str = ", ".join(temps_list) if temps_list else "нет данных"
    
    info = (
        f"CPU: {cpu}%\n"
        f"RAM: {ram.used // 1024**3}GB / {ram.total // 1024**3}GB ({ram.percent}%)\n"
        f"Диск: {disk.used // 1024**3}GB / {disk.total // 1024**3}GB ({disk.percent}%)\n"
        f"Температуры: {temps_str}"
    )

    prompt = f"{load_prompt(user_id)}\n\nТоварищ просит прокомментировать состояние компьютера:\n{info}\n\nРома:"
    
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(OLLAMA_URL, json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            })
            reply = r.json()["response"].strip()
    except Exception as e:
        print(f"Ошибка Ollama в stats: {e}")
        reply = "Завис мозг. Напиши ещё раз."
    
    await update.message.reply_text(f"📊 **Данные:**\n{info}\n\n💬 **Рома:** {reply}")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    msg = update.message.text
    
    if user_id not in history:
        history[user_id] = []
    
    history[user_id].append(f"Джонни: {msg}")
    if len(history[user_id]) > 20:
        history[user_id] = history[user_id][-20:]
    
    context_str = "\n".join(history[user_id])
    prompt = f"{load_prompt(user_id)}\n\nИстория:\n{context_str}\n\nРома:"
    
    try:
        async with httpx.AsyncClient(timeout=300) as client:
            r = await client.post(OLLAMA_URL, json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            })
            reply = r.json()["response"].strip()
    except Exception as e:
        print(f"Ошибка Ollama: {e}")
        reply = "Слушай, что-то у меня завис мозг. Напиши ещё раз."
    
    history[user_id].append(f"Рома: {reply}")
    await update.message.reply_text(reply)

def main():
    app = Application.builder().token(TOKEN).read_timeout(120).write_timeout(120).connect_timeout(120).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setprompt", setprompt))
    app.add_handler(CommandHandler("getprompt", getprompt))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    
    print("Рома онлайн!")
    app.run_polling()

if __name__ == "__main__":
    main()