import os
from threading import Thread
from flask import Flask
import telebot

# --- Flask server to keep Render free Web Service alive ---
app = Flask(name)

@app.route("/")
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def keep_alive():
    t = Thread(target=run_web, daemon=True)
    t.start()

# --- Telegram Bot ---
BOT_TOKEN = os.environ.get("BOT_TOKEN", "AAFQESmcmnWNLn58qT-st_ob2J9G9Hqz5aI")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "6028565929"))

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=["start"])
def handle_start(message):
    user = message.from_user
    first_name = user.first_name or "بدون اسم"
    user_id = user.id

    # Welcome message to the user
    bot.reply_to(
        message,
        f"هلا حبيب القلب {first_name} نورت 🧑‍💼\nاكتب رسالتك وسأقوم بتوصيلها"
    )

    # Notify admin when someone presses /start
    if user_id != ADMIN_ID:
        try:
            bot.send_message(
                ADMIN_ID,
                f"🚨 تنبيه: شخص جديد دخل البوت!\n"
                f"👤 الاسم: {first_name}\n"
                f"🆔 الآيدي: {user_id}"
            )
        except Exception as e:
            print(f"Failed to send start alert: {e}")

# Forward any non-/start message (text, photo, voice, document, etc.) to admin
@bot.message_handler(func=lambda m: True, content_types=[
    "text", "photo", "video", "audio", "voice", "document", "sticker", "animation", "location", "contact"
])
def handle_messages(message):
    user = message.from_user
    first_name = user.first_name or "بدون اسم"
    username = f"@{user.username}" if user.username else "لا يوجد"
    user_id = user.id

    # Don't loop if admin sends a message directly to the bot
    if user_id == ADMIN_ID:
        bot.reply_to(message, "وصلت هس اشوفها 🧑‍💼")
        return

    try:
        # 1) Forward the original message so admin sees the exact content
        bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)

        # 2) Send sender info right below it so it's clear who sent it
        bot.send_message(
            ADMIN_ID,
            f"📩 رسالة من: {first_name}\n"
            f"🔗 يوزر: {username}\n"
            f"🆔 آيدي: {user_id}"
        )

        # Confirm to the user
        bot.reply_to(message, "وصلت هس اشوفه 🧑‍💼")
    except Exception as e:
        print(f"Error forwarding message: {e}")
        bot.reply_to(message, "⚠️ صار خطأ أثناء إرسال الرسالة، حاول مرة ثانية.")

if name == "main":
    keep_alive()
    bot.remove_webhook()
    bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
