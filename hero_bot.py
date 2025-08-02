
import logging
import openai
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, ConversationHandler, filters
)

# === ТВОИ КЛЮЧИ ===
TELEGRAM_TOKEN = "8406925063:AAFVwpTqhKfrao5O4Y71fmfPkq_iunlFK_o"
OPENAI_API_KEY = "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"
openai.api_key = OPENAI_API_KEY

(NAME, CORE, STYLE, POWER, HERO, DONE) = range(6)

core_choices = [
    ["Справедливость", "Сила", "Хаос"],
    ["Свобода", "Защита слабых", "Месть за прошлое"],
    ["Импульсивность", "Холодный расчёт", "Спасение любимых"]
]

style_choices = [
    ["Тёмный минимализм", "Яркий и вызывающий", "Бело-чёрная строгость"],
    ["Неон и киберпанк", "Золото и аристократия", "Природные мотивы"],
    ["Броня и технологии", "Классика с плащом", "Что-то странное"]
]

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🦸 Привет, герой будущего!\n\n"
        "Я — HeroBot. Я помогу тебе найти свою супергеройскую силу и создать твоё уникальное альтер-эго.\n\n"
        "В конце ты получишь досье с образом, способностями, личностью и даже портретом.\n\n"
        "Готов?",
        reply_markup=ReplyKeyboardMarkup([["Да, вперёд! 🚀"]], one_time_keyboard=True, resize_keyboard=True)
    )
    return NAME

async def ask_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Расскажи немного о себе — только честно 😉\n"
        "Укажи свой пол, возраст, внешность и увлечения.",
        reply_markup=ReplyKeyboardRemove()
    )
    return CORE

async def ask_core(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['about'] = update.message.text
    await update.message.reply_text(
        "Что из этого тебе ближе всего? (Выбери не думая — это и есть твоя супероснова!)",
        reply_markup=ReplyKeyboardMarkup(core_choices, one_time_keyboard=True, resize_keyboard=True)
    )
    return STYLE

async def ask_style(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['core'] = update.message.text
    await update.message.reply_text(
        "Если бы у тебя был супергеройский костюм, как бы он выглядел?",
        reply_markup=ReplyKeyboardMarkup(style_choices, one_time_keyboard=True, resize_keyboard=True)
    )
    return POWER

async def ask_power(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['style'] = update.message.text
    await update.message.reply_text("Представь: ты просыпаешься с одной суперспособностью. Какая это сила?")
    return HERO

async def ask_hero(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['power'] = update.message.text
    await update.message.reply_text("Есть любимый супергерой? (Можно написать имя или пропустить)")
    return DONE

async def generate_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['hero'] = update.message.text
    await update.message.reply_text("🧬 Обрабатываю твою супергеройскую сущность...")

    prompt = f"""
Ты создаёшь супергеройское досье. Используй стиль комиксов.

Пол, возраст, внешность и увлечения: {context.user_data['about']}
Суть личности: {context.user_data['core']}
Визуальный стиль: {context.user_data['style']}
Суперсила: {context.user_data['power']}
Любимый герой: {context.user_data['hero']}

Ответь в формате:
Имя:
Личность:
Сила:
Происхождение силы:
Враг:
"""

    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    hero_profile = response.choices[0].message.content.strip()

    image_prompt = f"A superhero portrait, {context.user_data['about']}, style: {context.user_data['style']}, power: {context.user_data['power']}, comic book style, dramatic lighting"
    image_response = openai.Image.create(prompt=image_prompt, n=1, size="512x512")
    image_url = image_response['data'][0]['url']

    await update.message.reply_text(hero_profile)
    await update.message.reply_photo(photo=image_url)
    await update.message.reply_text(
        "Что хочешь сделать дальше?",
        reply_markup=ReplyKeyboardMarkup([["🔁 Пройти снова", "📤 Поделиться"]], resize_keyboard=True)
    )
    return ConversationHandler.END

if __name__ == '__main__':
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            NAME: MessageHandler(filters.TEXT, ask_name),
            CORE: MessageHandler(filters.TEXT, ask_core),
            STYLE: MessageHandler(filters.TEXT, ask_style),
            POWER: MessageHandler(filters.TEXT, ask_power),
            HERO: MessageHandler(filters.TEXT, ask_hero),
            DONE: MessageHandler(filters.TEXT, generate_result)
        },
        fallbacks=[]
    )
    app.add_handler(conv)
    app.run_polling()
