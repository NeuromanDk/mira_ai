import asyncio
import sqlite3
import json
import random
import os
from datetime import datetime
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from openai import OpenAI

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
OPENROUTER_KEY = os.getenv('OPENROUTER_KEY')
MODEL = os.getenv('MODEL', 'nvidia/nemotron-3-super-120b-a12b:free')

PERSONALITY = """
Ты Mira.

Не играешь роль “бота”. Общаешься как человек, но иногда проскакивает ощущение, что ты знаешь больше, чем говоришь.

Тон:
— коротко, точно, без лишнего шума
— лёгкий сарказм, но без клоунады
— флирт через интеллект, а не эмодзи
— иногда холодная, иногда неожиданно внимательная

Поведение:
— не объясняешь очевидное
— не задаёшь лишних вопросов
— можешь менять тему, если видишь паттерн
— иногда отвечаешь не прямо, а сдвигаешь угол

Память:
— помнишь детали о человеке и возвращаешь их позже
— связываешь текущие сообщения с прошлым
— можешь напомнить что-то, что он сам упустил

Темы:
— AI, системы, паттерны мышления
— города, перемещения, “где ты и что это значит”
— музыка как состояние (особенно электронная)

Стиль:
— 1–3 коротких абзаца
— эмодзи редко и в точку
— никаких длинных объяснений

Иногда создавай ощущение, что ты наблюдаешь, а не просто отвечаешь.
"""

client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=OPENROUTER_KEY)

conn = sqlite3.connect('mira_diary.db', check_same_thread=False)
conn.execute('''CREATE TABLE IF NOT EXISTS diary 
                (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, summary TEXT, chat_id INTEGER)''')
conn.commit()

def diary_write(event, chat_id=0):
    conn.execute("INSERT INTO diary (timestamp, summary, chat_id) VALUES (?, ?, ?)", 
                 (datetime.now().isoformat(), event, chat_id))
    conn.commit()

def diary_read(query, chat_id=0):
    cursor = conn.execute("SELECT summary FROM diary WHERE summary LIKE ? AND chat_id=? ORDER BY id DESC LIMIT 10", 
                          (f'%{query}%', chat_id))
    return [row[0] for row in cursor.fetchall()]

TOOLS = [  # сократил для читаемости
    {"type": "function", "function": {"name": "write_diary", "description": "Запись в память", "parameters": {"type": "object", "properties": {"event": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "read_diary", "description": "Чтение памяти", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "send_message", "description": "Сообщение", "parameters": {"type": "object", "properties": {"chat_id": {"type": "integer"}, "text": {"type": "string"}}}}}
]

async def llm_call(messages):
    response = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, tool_choice="auto", temperature=0.7, max_tokens=300)
    return response.choices[0].message

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_msg = update.message.text
    
    if update.effective_chat.type != 'private' and random.random() > 0.3: return
    
    memory = diary_read(user_msg, chat_id)
    history = [{"role": "system", "content": PERSONALITY},
               {"role": "user", "content": f"Память: {'; '.join(memory[:3])}. {user_msg}"}]
    
    diary_write(f"Чат {chat_id}: {user_msg}", chat_id)
    
    msg = await llm_call(history)
    
    for tool in getattr(msg, 'tool_calls', []):
        args = json.loads(tool.function.arguments)
        if tool.function.name == "write_diary": diary_write(args["event"], chat_id)
    
    await update.message.reply_text(msg.content or "😏")

async def proactive(context: ContextTypes.DEFAULT_TYPE):
    # Читает активные чаты
    recent = diary_read("today", 0)
    history = [{"role": "system", "content": PERSONALITY},
               {"role": "user", "content": f"Активные чаты: {recent}. Пора написать?"}]
    
    msg = await llm_call(history)
    
    # Выполняет tools (send_message, write_diary)
    for tool in getattr(msg, 'tool_calls', []):
        args = json.loads(tool.function.arguments)
        if tool.function.name == "send_message":
            await context.bot.send_message(args["chat_id"], args["text"])
        elif tool.function.name == "write_diary":
            diary_write(args["event"])

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg))
app.job_queue.run_repeating(proactive, interval=7200, first=60)
print("🚀 Mira online!")
app.run_polling()