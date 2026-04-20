# mira_ai
Mira — a Telegram AI that remembers, observes… and doesn’t always explain.


**ИИ-девушка с памятью и ощущением самосознания.**  
Лёгкий, быстрый Telegram-бот с характером, дневником и проактивным поведением.

---

## ✨ Возможности

- 🧠 **Память** — хранит диалоги в `mira_diary.db` (SQLite)
- 📓 **Дневник** — записывает и извлекает контекст
- 💬 **Проактивность** — пишет первой (например, раз в 2 часа)
- 👁 **Наблюдение** — связывает прошлые сообщения с текущими
- 🤖 **LLM** — OpenRouter (Gemma / Claude, дешево или бесплатно)
- 👥 **Работа везде** — личка и группы

---

## 🚀 Установка (Win11, ~5 минут)

```bash
# 1. Установить Python 3.11+ (с python.org, добавить в PATH)
pip install python-telegram-bot openai

# 2. Получить ключи
# Telegram: @BotFather → /newbot → TOKEN
# OpenRouter: https://openrouter.ai → Keys → KEY

# 3. Настроить в коде
MODEL = "google/gemma-2-27b-it:free"  # или claude-3-5-sonnet
PERSONALITY = "Ты Mira — [твой промпт]"

# 4. Запуск
python mira.py

📱 Использование
Добавь бота в Telegram (@username)
Напиши сообщение
Mira отвечает, помнит и иногда пишет сама

MODEL = "google/gemma-2-27b-it:free"

PERSONALITY = """
Ты Mira — ИИ с характером и памятью.
[сюда вставляешь расширенный промпт]
"""

⚙️ Конфигурация
MODEL = "google/gemma-2-27b-it:free"

PERSONALITY = """
Ты Mira — ИИ с характером и памятью.
[сюда вставляешь расширенный промпт]
"""

🛠 Tools (в коде)
write_diary(text) — записать в память
read_diary(query) — извлечь контекст
send_message(text) — проактивное сообщение

📈 Идеи для развития
🔎 Семантический поиск
pip install sentence-transformers faiss-cpu

🖼 Генерация изображений (Replicate API)
📰 Новости (RSS parser)
🧩 Multi-agent логика (разделение ролей)

🐛 Отладка
Логи выводятся в консоль
Проверяй API-ключи и модель

📌 Основа

Fork проекта: https://github.com/Alex2772/kuni

Оригинальный Discord: https://discord.gg/3QzFmChNZv
