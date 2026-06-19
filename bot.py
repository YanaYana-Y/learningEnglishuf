import logging
import random
import requests
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
import asyncio

# --- 1. ТОКЕН (ВСТАВЬТЕ СВОЙ!) ---
API_TOKEN = "8725595078:AAEa2oCkqBlbAxsaKAOFFSVZgCSvCuSfAwY"
logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# --- 2. СЛОВАРЬ ---
user_words = {
    "привет": {"en": "hello", "used": 0},
    "мир": {"en": "world", "used": 0},
    "книга": {"en": "book", "used": 0},
    "компьютер": {"en": "computer", "used": 0}
}

words_of_day = [
    {"ru": "вдохновение", "en": "inspiration"},
    {"ru": "удивительный", "en": "amazing"},
    {"ru": "дружба", "en": "friendship"},
]

# --- 3. КНОПКИ (ГЛАВНОЕ МЕНЮ) ---
def main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Перевод", callback_data="translate")],
        [InlineKeyboardButton(text="➕ Добавить слово", callback_data="add_word")],
        [InlineKeyboardButton(text="🎯 Викторина", callback_data="quiz")],
        [InlineKeyboardButton(text="📖 Мой словарь", callback_data="mydict")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="stats")]
    ])
    return keyboard

# --- 4. КОМАНДА /start (С КНОПКАМИ!) ---
@dp.message(Command("start"))
async def send_welcome(message: Message):
    word = random.choice(words_of_day)
    await message.answer(
        f"🇬🇧 *Привет! Я твой репетитор по английскому!*\n\n"
        f"✨ *Слово дня:* {word['ru']} — {word['en']}\n"
        f"📚 Всего слов в словаре: {len(user_words)}\n\n"
        f"⬇️ Выбери действие на кнопках ниже:",
        reply_markup=main_menu(),
        parse_mode="Markdown"
    )

# --- 5. КОМАНДА /help ---
@dp.message(Command("help"))
async def send_help(message: Message):
    await message.answer(
        "📚 *Команды бота:*\n"
        "• /start — главное меню\n"
        "• /help — эта справка\n"
        "• /add слово — добавить слово\n"
        "• /quiz — начать викторину\n"
        "• /mydict — показать словарь\n"
        "• /stats — статистика\n\n"
        "Или просто напиши слово — я переведу!",
        parse_mode="Markdown"
    )

# --- 6. ДОБАВЛЕНИЕ СЛОВА (ЧЕРЕЗ КНОПКУ) ---
@dp.message(Command("add"))
async def add_word_command(message: Message):
    text = message.text.replace("/add", "").strip().lower()
    if not text:
        await message.answer("✏️ Напиши: /add слово (например, /add собака)")
        return
    
    if text in user_words:
        await message.answer(f"✅ Слово '{text}' уже есть! Перевод: {user_words[text]['en']}")
        return
    
    # Просим ввести перевод
    await message.answer(f"📝 Напиши перевод слова '{text}' на английском одним сообщением:")
    
    # Запоминаем, что пользователь добавляет слово
    global waiting_for_translation, waiting_word
    waiting_for_translation = True
    waiting_word = text

# --- 7. ВИКТОРИНА ---
@dp.message(Command("quiz"))
async def quiz_command(message: Message):
    if len(user_words) < 2:
        await message.answer("📭 Добавь хотя бы 2 слова через /add, чтобы начать викторину!")
        return
    
    ru_word = random.choice(list(user_words.keys()))
    correct_en = user_words[ru_word]["en"]
    
    global quiz_answer
    quiz_answer = correct_en
    
    # Создаем кнопки с вариантами ответа
    wrong_answers = [w["en"] for w in user_words.values() if w["en"] != correct_en]
    random.shuffle(wrong_answers)
    options = [correct_en] + wrong_answers[:3]
    random.shuffle(options)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=opt, callback_data=f"quiz_ans_{opt}") for opt in options[:2]],
        [InlineKeyboardButton(text=opt, callback_data=f"quiz_ans_{opt}") for opt in options[2:]]
    ])
    
    await message.answer(f"❓ *Переведи на английский:* {ru_word}", reply_markup=keyboard, parse_mode="Markdown")

# --- 8. ПОКАЗАТЬ СЛОВАРЬ ---
@dp.message(Command("mydict"))
async def show_dict(message: Message):
    if not user_words:
        await message.answer("📭 Словарь пуст! Добавь слова через /add")
        return
    
    words_list = "\n".join([f"• {ru} — {user_words[ru]['en']}" for ru in user_words])
    await message.answer(f"📚 *Твой словарь ({len(user_words)} слов):*\n{words_list}", parse_mode="Markdown")

# --- 9. СТАТИСТИКА ---
@dp.message(Command("stats"))
async def show_stats(message: Message):
    total_words = len(user_words)
    learned = sum(1 for w in user_words.values() if w["used"] > 0)
    
    await message.answer(
        f"📊 *Твоя статистика:*\n\n"
        f"📚 Всего слов: {total_words}\n"
        f"✅ Выучено: {learned}\n"
        f"📈 Прогресс: {round(learned/total_words*100) if total_words>0 else 0}%\n\n"
        f"💪 Учи дальше! Каждый день — новое слово!",
        parse_mode="Markdown"
    )

# --- 10. ОБРАБОТЧИК КНОПОК (НОВИНКА!) ---
@dp.callback_query()
async def handle_buttons(callback: types.CallbackQuery):
    global quiz_answer
    
    if callback.data == "translate":
        await callback.message.answer("✏️ Напиши слово для перевода:")
        await callback.answer()
    
    elif callback.data == "add_word":
        await callback.message.answer("✏️ Напиши: /add слово (например, /add собака)")
        await callback.answer()
    
    elif callback.data == "quiz":
        await quiz_command(callback.message)
        await callback.answer()
    
    elif callback.data == "mydict":
        await show_dict(callback.message)
        await callback.answer()
    
    elif callback.data == "stats":
        await show_stats(callback.message)
        await callback.answer()
    
    elif callback.data.startswith("quiz_ans_"):
        answer = callback.data.replace("quiz_ans_", "")
        if answer == quiz_answer:
            await callback.message.answer("✅ *Правильно! Ты молодец!* 🎉", parse_mode="Markdown")
            # Увеличиваем счетчик использования слова
            for ru, data in user_words.items():
                if data["en"] == answer:
                    data["used"] += 1
                    break
        else:
            await callback.message.answer(f"❌ Неправильно. Правильный ответ: *{quiz_answer}*", parse_mode="Markdown")
        quiz_answer = None
        await callback.answer()

# --- 11. ОСНОВНОЙ ОБРАБОТЧИК СООБЩЕНИЙ ---
@dp.message()
async def handle_messages(message: Message):
    global waiting_for_translation, waiting_word, quiz_answer
    text = message.text.strip().lower()
    
    # Проверка на ответ в викторине
    if quiz_answer and text == quiz_answer:
        await message.answer("✅ *Правильно! Ты молодец!* 🎉", parse_mode="Markdown")
        for ru, data in user_words.items():
            if data["en"] == text:
                data["used"] += 1
                break
        quiz_answer = None
        return
    
    # Проверка на добавление слова
    if waiting_for_translation:
        if len(text.split()) == 1:
            user_words[waiting_word] = {"en": text, "used": 0}
            waiting_for_translation = False
            await message.answer(f"✅ *Слово '{waiting_word}' добавлено как '{text}'!*", parse_mode="Markdown")
            return
        else:
            await message.answer("📝 Напиши перевод ОДНИМ словом!")
            return
    
    # Перевод
    if text in user_words:
        user_words[text]["used"] += 1
        # Показываем транскрипцию (новинка!)
        await message.answer(
            f"🇷🇺 *{text}* → 🇬🇧 *{user_words[text]['en']}*\n"
            f"🔊 Пример произношения: /{user_words[text]['en']}/",
            parse_mode="Markdown"
        )
    else:
        found = False
        for ru, data in user_words.items():
            if data["en"] == text:
                data["used"] += 1
                await message.answer(
                    f"🇬🇧 *{text}* → 🇷🇺 *{ru}*\n"
                    f"🔊 Произношение: /{text}/",
                    parse_mode="Markdown"
                )
                found = True
                break
        
        if not found:
            try:
                url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{text}"
                response = requests.get(url)
                if response.status_code == 200:
                    data = response.json()
                    meaning = data[0]['meanings'][0]['definitions'][0]['definition']
                    await message.answer(
                        f"📖 *{text}* — *{meaning}*\n\n"
                        f"💡 Чтобы запомнить, напиши: /add {text} (а потом перевод)",
                        parse_mode="Markdown"
                    )
                else:
                    await message.answer(
                        "❌ *Я не знаю такого слова.*\n"
                        "✏️ Добавь его через /add слово",
                        parse_mode="Markdown"
                    )
            except:
                await message.answer("⚠️ Ошибка интернета. Использую сохраненные слова!")

# --- 12. ЗАПУСК ---
async def main():
    print("🤖 Бот-репетитор по английскому запущен!")
    print(f"📚 В словаре {len(user_words)} слов")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())