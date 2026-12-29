
import os
import logging
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

if not TOKEN or not ADMIN_ID:
    raise ValueError("BOT_TOKEN yoki ADMIN_ID sozlanmagan")

ADMIN_ID = int(ADMIN_ID)

bot = telebot.TeleBot(TOKEN, threaded=False)

PRODUCTS = {
    "ff": "💎 Free Fire",
    "pubg": "🎮 PUBG Mobile",
    "ml": "🟣 Mobile Legends",
    "premium": "⭐ Telegram Premium"
}

@bot.message_handler(commands=["start"])
def start(message):
    menu = InlineKeyboardMarkup(row_width=2)

    for key, name in PRODUCTS.items():
        menu.add(InlineKeyboardButton(name, callback_data=key))

    bot.send_message(
        message.chat.id,
        "🛍 BILOL DONAT SERVICE\n\n"
        "Xush kelibsiz!\nKerakli xizmatni tanlang:",
        reply_markup=menu
    )

@bot.callback_query_handler(func=lambda call: call.data in PRODUCTS)
def choose_product(call):
    bot.answer_callback_query(call.id)
    product = PRODUCTS[call.data]

    msg = bot.send_message(
        call.message.chat.id,
        f"✅ {product} tanlandi.\nO‘yin ID raqamingizni yuboring:"
    )

    bot.register_next_step_handler(msg, receive_id, product)

def receive_id(message, product):
    game_id = message.text.strip() if message.text else ""

    if not game_id or len(game_id) > 100:
        bot.send_message(
            message.chat.id,
            "ID noto‘g‘ri. /start orqali qayta boshlang."
        )
        return

    user = message.from_user
    username = f"@{user.username}" if user.username else "Username yo‘q"

    bot.send_message(
        ADMIN_ID,
        f"🛒 YANGI BUYURTMA\n\n"
        f"Xizmat: {product}\n"
        f"O‘yin ID: {game_id}\n"
        f"Ism: {user.first_name}\n"
        f"Username: {username}\n"
        f"Telegram ID: {user.id}"
    )

    bot.send_message(
        message.chat.id,
        "✅ Buyurtma so‘rovingiz adminga yuborildi!"
    )

print("BILOL DONAT BOT ISHGA TUSHDI!", flush=True)

bot.remove_webhook()
bot.infinity_polling(skip_pending=True, timeout=30)
