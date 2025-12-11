import telebot
from telebot import types

TOKEN = "7981506317:AAHebO73X7pDFhxFSMoXBr8J33VA1s6p_LU"
CHANNEL_ID = -1003221543154

bot = telebot.TeleBot(TOKEN)

user_data = {}
user_photos = {}
question_index = {}

DEFAULT_PHOTO = "https://i.imgur.com/placeholder.png"

questions = [
    {"text": "1️⃣ 💰 Цена в месяц?", "type": "text"},
    {"text": "2️⃣ 🏢 Комнат?", "type": "text"},
    {"text": "3️⃣ 🏷 Только аренда", "type": "fixed", "value": "Аренда"},
    {"text": "4️⃣ 📍 Город?", "type": "text"},
    {"text": "5️⃣ 🏘 Улица?", "type": "text"},
    {"text": "6️⃣ 📌 Район?", "type": "text"},
    {"text": "7️⃣ 🏠 Номер дома?", "type": "text"},
    {"text": "8️⃣ 📐 Площадь (м²)?", "type": "text"},
    {"text": "9️⃣ 📞 Телефон?", "type": "text"},
    {"text": "🔟 📊 Этаж?", "type": "text"},
    {"text": "11️⃣ 🏠 Тип дома? (панель/кирпич/монолит)", "type": "buttons", "options": ["панель","кирпич","монолит"]},
    {"text": "12️⃣ ⚡ Газ? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "13️⃣ 💡 Свет? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "14️⃣ 🌐 Интернет? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "15️⃣ 🛋 Мебель? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "16️⃣ 🛁 Кондиционер? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "17️⃣ 🏢 Балкон? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "18️⃣ 🛠 Ремонт? (новый/нет)", "type": "buttons", "options": ["новый","нет"]},
    {"text": "19️⃣ 📅 Дата добавления?", "type": "text"},
    {"text": "20️⃣ 🔥 Лифт? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "21️⃣ 📑 Красная книга? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "22️⃣ 🛡 Страховка? (да/нет)", "type": "buttons", "options": ["да","нет"]},
    {"text": "23️⃣ 📸 Фото (можно несколько, закончите /done)", "type": "photo"}
]

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Привет! 🏡 Бот для добавления квартир в аренду.\n/add -> добавить новую квартиру")

@bot.message_handler(commands=['add'])
def add(message):
    chat_id = message.chat.id
    user_data[chat_id] = []
    user_photos[chat_id] = []
    question_index[chat_id] = 0
    ask_question(chat_id)

def ask_question(chat_id):
    idx = question_index[chat_id]
    q = questions[idx]
    if q["type"] == "buttons":
        markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
        for opt in q["options"]:
            markup.add(opt)
        bot.send_message(chat_id, q["text"], reply_markup=markup)
    elif q["type"] == "text":
        bot.send_message(chat_id, q["text"])
    elif q["type"] == "fixed":
        user_data[chat_id].append(q["value"])
        question_index[chat_id] += 1
        ask_question(chat_id)
    elif q["type"] == "photo":
        bot.send_message(chat_id, q["text"])

@bot.message_handler(content_types=['text','photo'])
def handle_answer(message):
    chat_id = message.chat.id
    if chat_id not in question_index:
        return

    idx = question_index[chat_id]
    q = questions[idx]

    if q["type"] == "photo":
        if message.content_type == "photo":
            user_photos[chat_id].append(message.photo[-1].file_id)
            return
        elif message.text == "/done":
            publish_to_channel(chat_id)
            return
        else:
            bot.send_message(chat_id, "Отправьте фото! /done когда закончите")
            return
    else:
        if q["text"] == "1️⃣ 💰 Цена в месяц?":
            user_data[chat_id].append(f"{message.text} сом / месяц")
        else:
            user_data[chat_id].append(message.text)

    question_index[chat_id] += 1
    if question_index[chat_id] < len(questions):
        ask_question(chat_id)
    else:
        bot.send_message(chat_id, "📸 Теперь можно отправлять фото. /done когда закончите")

def publish_to_channel(chat_id):
    text = format_text(chat_id)
    if user_photos.get(chat_id):
        media = [types.InputMediaPhoto(p) for p in user_photos[chat_id]]
        media[0].caption = text + f"\n\n👤 Пользователь: @{chat_id}"
        media[0].parse_mode = "Markdown"
        bot.send_media_group(CHANNEL_ID, media)
    else:
        bot.send_photo(CHANNEL_ID, DEFAULT_PHOTO, caption=text + f"\n\n👤 Пользователь: @{chat_id}", parse_mode="Markdown")
    bot.send_message(chat_id, "✅ Ваша квартира автоматически опубликована в канал!")
    reset(chat_id)

def format_text(user_id):
    text = "🏡 *Квартира (аренда)*\n\n"
    for i, q in enumerate(questions):
        if q["type"] not in ["photo","fixed"]:
            text += f"{q['text']} {user_data[user_id][i]}\n"
    return text

def reset(user_id):
    user_data.pop(user_id, None)
    user_photos.pop(user_id, None)
    question_index.pop(user_id, None)

print("✅ Bot running (автоматическая публикация, фото при наличии или авто, полный адрес, цена в месяц)...")
bot.infinity_polling()

