
import os
import logging
import telebot
from flask import Flask, request, abort
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")
SECRET = os.getenv("WEBHOOK_SECRET")
URL = os.getenv("RENDER_EXTERNAL_URL")

if not all([TOKEN, ADMIN_ID, SECRET, URL]):
    raise ValueError("Environment sozlamalari yetishmayapti")

ADMIN_ID = int(ADMIN_ID)

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

PRODUCTS = {
    "ff": "💎 Free Fire",
    "pubg": "🎮 PUBG Mobile",
    "ml": "🟣 Mobile Legends",
    "premium": "⭐ Telegram Premium"
}


@bot.message_handler(commands=["start"])
def start(message):
    logger.info("START komandasi qabul qilindi")

    menu = InlineKeyboardMarkup(row_width=2)

    for key, name in PRODUCTS.items():
        menu.add(
            InlineKeyboardButton(name, callback_data=key)
        )

    bot.send_message(
        message.chat.id,
        "🛍 BILOL DONAT SERVICE\n\nXush kelibsiz!\nKerakli xizmatni tanlang:",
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
        bot.send_message(message.chat.id, "ID noto‘g‘ri. /start orqali qayta boshlang.")
        return

    user = message.from_user
    username = f"@{user.username}" if user.username else "Username yo‘q"

    admin_text = (
        "🛒 YANGI BUYURTMA\n\n"
        f"Xizmat: {product}\n"
        f"O‘yin ID: {game_id}\n"
        f"Ism: {user.first_name}\n"
        f"Username: {username}\n"
        f"Telegram ID: {user.id}"
    )

    try:
        bot.send_message(ADMIN_ID, admin_text)
        bot.send_message(message.chat.id, "✅ Buyurtma so‘rovingiz adminga yuborildi!")
    except Exception:
        logger.exception("Buyurtma yuborishda xato")
        bot.send_message(message.chat.id, "Xatolik yuz berdi.")


@app.route("/", methods=["GET"])
def home():
    return "BILOL DONAT SERVICE bot ishlayapti!"


@app.route("/webhook/" + SECRET, methods=["POST"])
def webhook():
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != SECRET:
        abort(403)

    try:
        update = telebot.types.Update.de_json(
            request.get_data().decode("utf-8")
        )

        logger.info("Update turi: message=%s, text=%s",
                    bool(update.message),
                    update.message.text[:30] if update.message and update.message.text else "MATN YOQ")

        bot.process_new_updates([update])
        return "OK", 200

    except Exception:
        logger.exception("WEBHOOK XATOSI")
        return "ERROR", 500


bot.remove_webhook()
bot.set_webhook(
    url=f"{URL}/webhook/{SECRET}",
    secret_token=SECRET
)

logger.info("Webhook muvaffaqiyatli sozlandi")
