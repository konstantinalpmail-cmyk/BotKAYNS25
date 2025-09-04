import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.client.bot import DefaultBotProperties
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ChatMemberUpdated
from flask import Flask
import threading
import os

# -----------------------------
# Настройки бота
# -----------------------------
API_TOKEN = os.environ.get("API_TOKEN")  # 🔑 токен обязательно через переменную окружения
CHANNEL_ID = "@konstantinlivecast"

if not API_TOKEN:
    raise ValueError("❌ Не найден API_TOKEN! Установи переменную окружения.")

logging.basicConfig(level=logging.INFO)

bot = Bot(
    token=API_TOKEN,
    default=DefaultBotProperties(parse_mode="HTML")
)
dp = Dispatcher()

# -----------------------------
# 1. Мини-сервер для "поддержки жизни"
# -----------------------------
app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

def keep_alive():
    t = threading.Thread(target=run_web)
    t.daemon = True
    t.start()

# -----------------------------
# 2. Общий контент (текст + кнопки)
# -----------------------------
def get_main_message(user: types.User | None = None):
    keyboard_all = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Слушать в Telegram 🎧", url="https://t.me/mavestreambot/app?startapp=konstantinlivecast")],
        [InlineKeyboardButton(text="Apple Podcasts 🍏", url="https://podcasts.apple.com/us/podcast/%D0%BA%D0%BE%D0%BD%D1%81%D1%82%D0%B0%D0%BD%D1%82%D0%B8%D0%BD-%D1%8F-%D0%BD%D0%B5-%D1%81%D1%86%D0%B5%D0%BD%D0%B0%D1%80%D0%B8%D0%B9/id1828772897")],
        [InlineKeyboardButton(text="Яндекс Музыка 🎵", url="https://music.yandex.ru/album/37556314")],
        [InlineKeyboardButton(text="Сайт 📱", url="https://creat.mave.digital")],
        [InlineKeyboardButton(text="«Приключения Зелёного» на ЛитРес 📖", url="https://www.litres.ru/72435838/")],
        [InlineKeyboardButton(text="«Приключения Зелёного» на Ридеро 📘", url="https://ridero.ru/books/priklyuchenie_zelyonogo/")]
    ])

    if user:
        name = f"@{user.username}" if user.username else f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        message_text = (
            f"Привет, {name}! 👋\n\n"
            "Добро пожаловать в канал <b>«КЯНС»</b>!\n\n"
            "🎙 Здесь я делюсь мыслями, историями и подкастами, которые помогают смотреть на привычное по-новому. "
            "👇 Выбирай удобную площадку и слушай.\n\n"
            "📚 Недавно я написал рассказ <b>«Приключения Зелёного»</b>. "
            "Книгу можно купить на ЛитРес и Ридеро."
        )
    else:
        message_text = (
            "🎙 Подкаст <b>«КЯНС»</b> для новых и старых слушателей!\n\n"
            "Каждые 3 дня тут новые мысли, истории и подкасты. "
            "👇 Выбирай площадку и слушай.\n\n"
            "📚 Также доступна моя книга <b>«Приключения Зелёного»</b> на ЛитРес и Ридеро."
        )

    return message_text, keyboard_all

# -----------------------------
# 3. Приветствие и отписка
# -----------------------------
@dp.chat_member()
async def chat_member_update(update: ChatMemberUpdated):
    user = update.from_user
    status = update.new_chat_member.status
    old_status = update.old_chat_member.status

    if status == "member":
        msg, kb = get_main_message(user)
        try:
            await bot.send_message(user.id, msg, reply_markup=kb)
            logging.info(f"✅ Приветствие отправлено {user.id}")
        except Exception as e:
            logging.error(f"❌ Ошибка при приветствии {user.id}: {e}")

    elif old_status == "member" and status == "left":
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Вернуться", url="https://t.me/konstantinlivecast")]
        ])
        goodbye_text = f"Очень жаль, что вы отписались, {user.full_name} 😔"
        try:
            await bot.send_message(user.id, goodbye_text, reply_markup=kb)
            logging.info(f"📤 Сообщение об отписке отправлено {user.id}")
        except Exception as e:
            logging.error(f"❌ Ошибка при отписке {user.id}: {e}")

# -----------------------------
# 4. Периодическая рассылка
# -----------------------------
async def send_regular_post():
    while True:
        try:
            msg, kb = get_main_message()
            await bot.send_message(CHANNEL_ID, msg, reply_markup=kb)
            logging.info("📢 Пост отправлен в канал")
        except Exception as e:
            logging.error(f"❌ Ошибка при посте: {e}")
        await asyncio.sleep(3 * 24 * 60 * 60)

# -----------------------------
# 5. Запуск
# -----------------------------
async def main():
    keep_alive()
    asyncio.create_task(send_regular_post())
    logging.info("🚀 Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("🛑 Бот остановлен")
