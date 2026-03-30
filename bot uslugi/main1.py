import telebot
from telebot import types
import sqlite3
from datetime import datetime, timedelta

bot = telebot.TeleBot('8281336494:AAFYIPc6xhAWXCSvIPRxDHUMxPy2f87X7zs')

ADMIN_ID = 8592701088

user_data = {}

conn = sqlite3.connect('barber.db', check_same_thread=False)
cursor = conn.cursor()

# создаём таблицу
cursor.execute('''
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    service TEXT,
    day TEXT,
    time TEXT
)
''')
conn.commit()


@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add('Мужская стрижка', 'Женская стрижка')

    bot.send_message(message.chat.id, 'Выберите услугу:', reply_markup=markup)


@bot.message_handler(content_types=['text'])
def service(message):
    user_data[message.chat.id] = {'service': message.text}

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    today = datetime.now()
    day1 = (today + timedelta(days=1)).strftime('%d.%m')
    day2 = (today + timedelta(days=2)).strftime('%d.%m')
    day3 = (today + timedelta(days=3)).strftime('%d.%m')
    day4 = (today + timedelta(days=4)).strftime('%d.%m')
    day5 = (today + timedelta(days=5)).strftime('%d.%m')
    day6 = (today + timedelta(days=6)).strftime('%d.%m')


    markup.add(day1, day2, day3, day4, day5, day6)

    bot.send_message(message.chat.id, 'Выберите день:', reply_markup=markup)
    bot.register_next_step_handler(message, day_step)


def day_step(message):
    user_data[message.chat.id]['day'] = message.text

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add('12:00', '15:00', '18:00')

    bot.send_message(message.chat.id, 'Выберите время:', reply_markup=markup)
    bot.register_next_step_handler(message, time_step)


def time_step(message):
    user_id = message.chat.id
    day = user_data[user_id]['day']
    time = message.text

    # проверяем занятость
    cursor.execute(
        "SELECT * FROM bookings WHERE day=? AND time=?",
        (day, time)
    )
    result = cursor.fetchone()

    if result:
        bot.send_message(message.chat.id, '❌ Это время уже занято, выберите другое')
        bot.register_next_step_handler(message, time_step)
        return

    # сохраняем в базу
    data = user_data[user_id]

    cursor.execute(
        "INSERT INTO bookings (user_id, service, day, time) VALUES (?, ?, ?, ?)",
        (user_id, data['service'], day, time)
    )
    conn.commit()

    # клиенту
    bot.send_message(message.chat.id,
        f"✅ Вы записаны!\n\n"
        f"Услуга: {data['service']}\n"
        f"День: {day}\n"
        f"Время: {time}"
    )

    # мастеру
    bot.send_message(ADMIN_ID,
        f"📩 Новая запись!\n\n"
        f"Услуга: {data['service']}\n"
        f"День: {day}\n"
        f"Время: {time}\n"
        f"Клиент: @{message.from_user.username}"
    )


bot.polling(none_stop=True)