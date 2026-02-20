import telebot
from telebot import types
import sqlite3
import time
import threading
import random
import os
from requests.exceptions import ConnectionError, ReadTimeout

# --- НАСТРОЙКИ ---
ADMIN_IDS = [8021206241, 5180469992]
TOKEN = '8140004748:AAEpCGgt3ehdEJJi92or79vg5lnj5fpK4bs'
BOT_USERNAME = 'pythonone34_bot' 
bot = telebot.TeleBot(TOKEN)
DB_FILE = 'empire_final_safe.db'

# --- БИЗНЕСЫ С ФОТО ---
BIZ = {
    'coffee': {'name': '☕️ Кофейня', 'cost': 1500, 'inc': 750, 'img': 'https://images.pexels.com/photos/312418/pexels-photo-312418.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'car': {'name': '🚗 Автосалон', 'cost': 3000, 'inc': 1500, 'img': 'https://images.pexels.com/photos/3912983/pexels-photo-3912983.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'hotel': {'name': '🏨 Отель', 'cost': 6000, 'inc': 3000, 'img': 'https://images.pexels.com/photos/258154/pexels-photo-258154.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'oil': {'name': '🛢 Нефтевышка', 'cost': 12000, 'inc': 6000, 'img': 'https://images.pexels.com/photos/257448/pexels-photo-257448.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'restaurant': {'name': '🍽 Ресторан', 'cost': 24000, 'inc': 12000, 'img': 'https://images.pexels.com/photos/941861/pexels-photo-941861.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'club': {'name': '🎵 Ночной клуб', 'cost': 48000, 'inc': 24000, 'img': 'https://images.pexels.com/photos/2747449/pexels-photo-2747449.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'casino': {'name': '🎰 Казино', 'cost': 96000, 'inc': 48000, 'img': 'https://images.pexels.com/photos/262978/pexels-photo-262978.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'bank': {'name': '🏦 Банк', 'cost': 192000, 'inc': 96000, 'img': 'https://images.pexels.com/photos/259280/pexels-photo-259280.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'factory': {'name': '🏭 Завод', 'cost': 300000, 'inc': 150000, 'img': 'https://images.pexels.com/photos/268351/pexels-photo-268351.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'airport': {'name': '✈️ Аэропорт', 'cost': 500000, 'inc': 250000, 'img': 'https://images.pexels.com/photos/358319/pexels-photo-358319.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'port': {'name': '⚓️ Морской порт', 'cost': 700000, 'inc': 350000, 'img': 'https://images.pexels.com/photos/36487/above-adventure-aerial-air.jpg?auto=compress&cs=tinysrgb&w=600'},
    'techpark': {'name': '💻 Технопарк', 'cost': 1000000, 'inc': 500000, 'img': 'https://images.pexels.com/photos/325229/pexels-photo-325229.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'cosmo': {'name': '🚀 Космодром', 'cost': 1250000, 'inc': 700000, 'img': 'https://images.pexels.com/photos/586056/pexels-photo-586056.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'island': {'name': '🏝 Остров', 'cost': 1500000, 'inc': 850000, 'img': 'https://images.pexels.com/photos/457882/pexels-photo-457882.jpeg?auto=compress&cs=tinysrgb&w=600'},
    'city': {'name': '🌆 Мегаполис', 'cost': 3100000, 'inc': 1500000, 'img': 'https://images.pexels.com/photos/313782/pexels-photo-313782.jpeg?auto=compress&cs=tinysrgb&w=600'}
}

# --- МАШИНЫ (БЕЗ ФОТО, НО С ЦЕНАМИ) ---
CARS = {
    'toyota': {'name': '🚙 Toyota Camry', 'cost': 350000},
    'bmw': {'name': '🚀 BMW M5 F90', 'cost': 1500000},
    'lamb': {'name': '🏎 Lamborghini Urus', 'cost': 2500000},
    'bugatti': {'name': '🛸 Bugatti Chiron', 'cost': 5000000},
    'ferrari': {'name': '🐎 Ferrari F8', 'cost': 6500000},
    'porsche': {'name': '🏁 Porsche 911', 'cost': 7500000},
    'priora': {'name': '🚜 Lada Priora', 'cost': 8500000},
    'tesla': {'name': '⚡️ Tesla Model Y', 'cost': 10000000},
    'jaguar': {'name': '🏎 Jaguar XFR', 'cost': 11500000},
    'rolls': {'name': '💎 Rolls-Royce Spectre', 'cost': 20000000},
    'koenigsegg': {'name': '🌌 Koenigsegg Jesko', 'cost': 35000000},
    'cls': {'name': '👑 Mercedes CLS 63 AMG', 'cost': 1000000000}
}

# --- СЛОТЫ В КАЗИНО С ФОТО ---
SLOTS = {
    'classic': {'name': '🎰 Классический', 'bet': 10000, 'mult': 2, 'desc': 'Удвоение ставки', 
                'img': 'https://images.pexels.com/photos/270440/pexels-photo-270440.jpeg?auto=compress&cs=tinysrgb&w=600', 'emoji': '🎰'},
    'vip': {'name': '💎 VIP слот', 'bet': 50000, 'mult': 2, 'desc': 'Двойной выигрыш', 
            'img': 'https://images.pexels.com/photos/271192/pexels-photo-271192.jpeg?auto=compress&cs=tinysrgb&w=600', 'emoji': '💎'},
    'mega': {'name': '🚀 Мега слот', 'bet': 100000, 'mult': 3, 'desc': 'x3 к выигрышу', 
             'img': 'https://images.pexels.com/photos/271189/pexels-photo-271189.jpeg?auto=compress&cs=tinysrgb&w=600', 'emoji': '🚀'},
    'giga': {'name': '⚡️ Гига слот', 'bet': 150000, 'mult': 10, 'desc': 'x5 ставки!', 
             'img': 'https://images.pexels.com/photos/271190/pexels-photo-271190.jpeg?auto=compress&cs=tinysrgb&w=600', 'emoji': '⚡️'},
    'legendary': {'name': '👑 Легендарный', 'bet': 250000, 'mult': 7, 'desc': 'x7 множитель', 
                  'img': 'https://images.pexels.com/photos/271193/pexels-photo-271193.jpeg?auto=compress&cs=tinysrgb&w=600', 'emoji': '👑'},
    'cosmic': {'name': '🌌 Космический', 'bet': 500000, 'mult': 10, 'desc': 'x10 ДЖЕКПОТ!', 
               'img': 'https://images.pexels.com/photos/271191/pexels-photo-271191.jpeg?auto=compress&cs=tinysrgb&w=600', 'emoji': '🌌'}
}

# --- ФОТО ДЛЯ РАНГОВ ---
RANK_PHOTOS = {
    'novice': 'https://images.pexels.com/photos/351265/pexels-photo-351265.jpeg?auto=compress&cs=tinysrgb&w=600',
    'businessman': 'https://images.pexels.com/photos/3760069/pexels-photo-3760069.jpeg?auto=compress&cs=tinysrgb&w=600',
    'millionaire': 'https://images.pexels.com/photos/259280/pexels-photo-259280.jpeg?auto=compress&cs=tinysrgb&w=600',
    'oligarh': 'https://images.pexels.com/photos/264636/pexels-photo-264636.jpeg?auto=compress&cs=tinysrgb&w=600',
    'magnat': 'https://images.pexels.com/photos/164527/pexels-photo-164527.jpeg?auto=compress&cs=tinysrgb&w=600',
    'legend': 'https://images.pexels.com/photos/3769138/pexels-photo-3769138.jpeg?auto=compress&cs=tinysrgb&w=600'
}

# --- ФОТО ДЛЯ СТАРТА ---
START_PHOTOS = {
    'welcome': 'https://images.pexels.com/photos/3769138/pexels-photo-3769138.jpeg?auto=compress&cs=tinysrgb&w=600',
    'welcome_back': 'https://images.pexels.com/photos/2102416/pexels-photo-2102416.jpeg?auto=compress&cs=tinysrgb&w=600'
}

# --- БАЗА ДАННЫХ ---
def get_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, name TEXT, username TEXT, balance REAL DEFAULT 1000.0, 
                  last_collect INTEGER, last_bonus INTEGER DEFAULT 0,
                  referrer_id INTEGER DEFAULT 0)''')
    
    for biz_id in BIZ.keys():
        try:
            conn.execute(f"ALTER TABLE users ADD COLUMN {biz_id} INTEGER DEFAULT 0")
        except:
            pass
    
    for car_id in CARS.keys():
        try:
            conn.execute(f"ALTER TABLE users ADD COLUMN {car_id} INTEGER DEFAULT 0")
        except:
            pass
    
    conn.execute('''CREATE TABLE IF NOT EXISTS promos (code TEXT PRIMARY KEY, prize INTEGER, uses INTEGER DEFAULT 1)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS used_promos (user_id INTEGER, code TEXT)''')
    conn.commit()
    conn.close()

init_db()

def get_user(uid):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    conn.close()
    return user

def get_user_by_nick(nick):
    nick = nick.replace("@", "").lower()
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE LOWER(username) = ?", (nick,)).fetchone()
    conn.close()
    return user

def collect_profit(uid):
    u = get_user(uid)
    if not u: 
        return 0
    now = int(time.time())
    
    income = 0
    for biz_id, biz_data in BIZ.items():
        if biz_id in u.keys():
            income += u[biz_id] * biz_data['inc']
    
    profit = (income / 3600) * (now - u['last_collect'])
    new_bal = u['balance'] + profit
    conn = get_db()
    conn.execute("UPDATE users SET balance=?, last_collect=? WHERE id=?", (new_bal, now, uid))
    conn.commit()
    conn.close()
    return new_bal

def main_kb():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    markup.add("📊 Профиль", "⚒ Работа", "🏢 Бизнес", "🏎 Автосалон", "🎰 Казино", "🎁 Бонус", "🏆 Топ", "🤝 Рефы", "💸 Перевод", "🎫 Промо", "📦 Кейс")
    return markup

# ========== КРАСИВЫЙ СТАРТ ==========
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    uname = message.from_user.first_name
    unick = message.from_user.username
    
    u = get_user(uid)
    if not u:
        ref_id = 0
        args = message.text.split()
        if len(args) > 1 and args[1].isdigit():
            ref_id = int(args[1])
            if ref_id != uid:
                conn = get_db()
                conn.execute("UPDATE users SET balance = balance + 15000 WHERE id = ?", (ref_id,))
                conn.commit()
                conn.close()
        
        conn = get_db()
        conn.execute("INSERT INTO users (id, name, username, last_collect, last_bonus, referrer_id) VALUES (?, ?, ?, ?, ?, ?)", 
                     (uid, uname, unick, int(time.time()), 0, ref_id))
        conn.commit()
        conn.close()
        
        welcome_text = f"""
╔══════════════════╗
┃  👑 ДОБРО ПОЖАЛОВАТЬ  ┃
╚══════════════════╝

🌟 Привет, <b>{uname}</b>!

╔═══════════════╗
┃   ЧТО ТЕБЯ ЖДЁТ   ┃
╚═══════════════╝

┌─ 🏢 <b>15+ БИЗНЕСОВ</b>
├ От кофейни до мегаполиса
├ Пассивный доход каждый час
└ Строй свою империю!

┌─ 🏎 <b>12 МАШИН</b>
├ От Camry до CLS 63 AMG
├ Крутой гараж
└ Открывай кейсы!

┌─ 🎰 <b>КАЗИНО</b>
├ 6 разных слотов
├ Множители до x10
└ Срывай джекпоты!

🎁 <b>СТАРТОВЫЙ БОНУС:</b> 1000$

🤝 <b>РЕФЕРАЛЫ:</b> +15,000$ за друга

╔═══════════════╗
┃   🆙ОБНОВЛЕНИЕ   ┃
╚═══════════════╝
      <b>Глобальне изменения</b>
Практически весь визуал изменён, изменена экономика теперь всё дешевле на пару ноликов! Чтобы не резало глазки. Новые бизнесы, слоты в казино, а главное: ВАЙП. Все ваши деньги, бизнесы,
тачки сгорели, чтобы было интересно развиваться с новым функционалом, добавлена новая функция в профиле: внизу кнопка ПОСМОТРЕТЬ ЧУЖОЙ ПРОФИЛЬ жми на неё, вводи юзернейм игрока и смотри чего он добился. Ради вайпа пришлось пожертвовать фотками тачек в автосалоне. Напоминаем: Админы: @moggesq и @daxentez

✨ <i>Начинай свой путь к богатству!</i>
        """
        
        bot.send_photo(
            uid,
            START_PHOTOS['welcome'],
            caption=welcome_text,
            parse_mode="HTML",
            reply_markup=main_kb()
        )
    else:
        welcome_back = f"""
╔══════════════════╗
┃  👑 С ВОЗВРАЩЕНИЕМ  ┃
╚══════════════════╝

🌟 С возвращением, <b>{uname}</b>!

💰 Твой баланс: <b>{int(collect_profit(uid)):,}$</b>

╔═══════════════╗
┃   🆙ОБНОВЛЕНИЕ   ┃
╚═══════════════╝
      <b>Глобальне изменения</b>
Практически весь визуал изменён, изменена экономика теперь всё дешевле на пару ноликов! Чтобы не резало глазки. Новые бизнесы, слоты в казино, а главное: ВАЙП. Все ваши деньги, бизнесы,
тачки сгорели, чтобы было интересно развиваться с новым функционалом, добавлена новая функция в профиле: внизу кнопка ПОСМОТРЕТЬ ЧУЖОЙ ПРОФИЛЬ жми на неё, вводи юзернейм игрока и смотри чего он добился. Ради вайпа пришлось пожертвовать фотками тачек в автосалоне. Напоминаем: Админы: @moggesq и @daxentez

⬇️ Выбери действие ⬇️
        """
        
        bot.send_photo(
            uid,
            START_PHOTOS['welcome_back'],
            caption=welcome_back,
            parse_mode="HTML",
            reply_markup=main_kb()
        )

# ========== КРАСИВЫЙ ПРОФИЛЬ ==========
@bot.message_handler(func=lambda message: message.text == "📊 Профиль")
def show_profile(message):
    uid = message.chat.id
    bal = collect_profit(uid)
    u = get_user(uid)
    
    if not u:
        return
    
    # Считаем бизнесы и доход
    biz_count = 0
    biz_list = []
    income = 0
    
    for biz_id, biz_data in BIZ.items():
        if biz_id in u.keys() and u[biz_id] > 0:
            biz_count += u[biz_id]
            income += u[biz_id] * biz_data['inc']
            biz_list.append(f"├ {biz_data['name']} ×{u[biz_id]}")
    
    # Считаем машины
    car_count = 0
    car_list = []
    for car_id, car_data in CARS.items():
        if car_id in u.keys() and u[car_id] > 0:
            car_count += u[car_id]
            car_list.append(f"├ {car_data['name']} ×{u[car_id]}")
    
    # Определяем ранг и фото
    if bal < 10000:
        rank = "🌱 НОВИЧОК"
        rank_emoji = "🌱"
        photo = RANK_PHOTOS['novice']
    elif bal < 100000:
        rank = "🔰 БИЗНЕСМЕН"
        rank_emoji = "💼"
        photo = RANK_PHOTOS['businessman']
    elif bal < 1000000:
        rank = "💎 МИЛЛИОНЕР"
        rank_emoji = "💰"
        photo = RANK_PHOTOS['millionaire']
    elif bal < 10000000:
        rank = "👑 ОЛИГАРХ"
        rank_emoji = "🏦"
        photo = RANK_PHOTOS['oligarh']
    elif bal < 100000000:
        rank = "🚀 МАГНАТ"
        rank_emoji = "⭐️"
        photo = RANK_PHOTOS['magnat']
    else:
        rank = "🌌 ЛЕГЕНДА"
        rank_emoji = "👑"
        photo = RANK_PHOTOS['legend']
    
    # Прогресс до следующего ранга
    if bal < 10000:
        next_rank = "🔰 БИЗНЕСМЕН"
        need = 100000 - bal
        progress = (bal / 100000) * 100
    elif bal < 100000:
        next_rank = "💎 МИЛЛИОНЕР"
        need = 1000000 - bal
        progress = (bal / 1000000) * 100
    elif bal < 1000000:
        next_rank = "👑 ОЛИГАРХ"
        need = 1000000 - bal
        progress = (bal / 1000000) * 100
    elif bal < 10000000:
        next_rank = "🚀 МАГНАТ"
        need = 10000000 - bal
        progress = (bal / 10000000) * 100
    elif bal < 100000000:
        next_rank = "🌌 ЛЕГЕНДА"
        need = 100000000 - bal
        progress = (bal / 100000000) * 100
    else:
        next_rank = "∞ БОГ"
        need = 0
        progress = 100
    
    # Полоска прогресса
    bar_length = 11
    filled = int(progress / 100 * bar_length)
    bar = "🟩" * filled + "⬜️" * (bar_length - filled)
    
    profile_text = f"""
╔══════════════════════╗
┃     👑 ПРОФИЛЬ ИГРОКА     ┃
╚══════════════════════╝

┌─ 👤 <b>ЛИЧНЫЕ ДАННЫЕ</b>
├ 🏷 Имя: <b>{u['name']}</b>
├ 🆔 ID: <code>{uid}</code>
├ ⭐️ Ранг: {rank_emoji} <b>{rank}</b>
└ 📱 Юзернейм: @{u['username'] if u['username'] else 'нет'}

┌─ 💰 <b>ФИНАНСЫ</b>
├ 💵 Баланс: <b>{int(bal):,} $</b>
├ 📈 Доход/час: <b>{int(income):,} $</b>
├ 💳 В секунду: <b>{int(income/3600):,} $</b>
└ 🏦 В банке: <b>{int(u['balance']):,} $</b>

┌─ 🏢 <b>БИЗНЕСЫ [{biz_count}]</b>
{chr(10).join(biz_list) if biz_list else '└ ❌ Нет бизнесов'}

┌─ 🏎 <b>ГАРАЖ [{car_count}]</b>
{chr(10).join(car_list) if car_list else '└ ❌ Нет машин'}

┌─ 📊 <b>ПРОГРЕСС</b>
├ 🎯 До {next_rank}: <b>{int(need):,}$</b>
├ {bar} <b>{progress:.1f}%</b>
└ ✨ <i>{rank}</i>
    """
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("👀 Посмотреть чужой профиль", callback_data="view_other_profile"))
    
    bot.send_photo(
        uid, 
        photo, 
        caption=profile_text, 
        parse_mode="HTML",
        reply_markup=markup
    )

# ========== ПРОСМОТР ЧУЖОГО ПРОФИЛЯ ==========
@bot.callback_query_handler(func=lambda call: call.data == "view_other_profile")
def ask_for_profile(call):
    msg = bot.send_message(call.message.chat.id, "📝 Введите ID или @username игрока:")
    bot.register_next_step_handler(msg, show_other_profile)

def show_other_profile(message):
    uid = message.chat.id
    target_input = message.text.strip()
    
    # Определяем, ID это или юзернейм
    if target_input.isdigit():
        target_id = int(target_input)
        target_user = get_user(target_id)
    else:
        # Убираем @ если есть
        target_input = target_input.replace("@", "")
        target_user = get_user_by_nick(target_input)
    
    if not target_user:
        bot.send_message(uid, "❌ Такого игрока не существует!")
        return
    
    # Обновляем баланс целевого игрока
    collect_profit(target_user['id'])
    
    # Получаем свежие данные
    target_user = get_user(target_user['id'])
    
    # Собираем данные о целевом игроке
    target_id = target_user['id']
    
    # Считаем бизнесы и доход
    biz_count = 0
    biz_list = []
    income = 0
    
    for biz_id, biz_data in BIZ.items():
        if biz_id in target_user.keys() and target_user[biz_id] > 0:
            biz_count += target_user[biz_id]
            income += target_user[biz_id] * biz_data['inc']
            biz_list.append(f"├ {biz_data['name']} ×{target_user[biz_id]}")
    
    # Считаем машины
    car_count = 0
    car_list = []
    for car_id, car_data in CARS.items():
        if car_id in target_user.keys() and target_user[car_id] > 0:
            car_count += target_user[car_id]
            car_list.append(f"├ {car_data['name']} ×{target_user[car_id]}")
    
    # Определяем ранг
    bal = target_user['balance']
    if bal < 10000:
        rank = "🌱 НОВИЧОК"
        rank_emoji = "🌱"
        photo = RANK_PHOTOS['novice']
    elif bal < 100000:
        rank = "🔰 БИЗНЕСМЕН"
        rank_emoji = "💼"
        photo = RANK_PHOTOS['businessman']
    elif bal < 1000000:
        rank = "💎 МИЛЛИОНЕР"
        rank_emoji = "💰"
        photo = RANK_PHOTOS['millionaire']
    elif bal < 10000000:
        rank = "👑 ОЛИГАРХ"
        rank_emoji = "🏦"
        photo = RANK_PHOTOS['oligarh']
    elif bal < 100000000:
        rank = "🚀 МАГНАТ"
        rank_emoji = "⭐️"
        photo = RANK_PHOTOS['magnat']
    else:
        rank = "🌌 ЛЕГЕНДА"
        rank_emoji = "👑"
        photo = RANK_PHOTOS['legend']
    
    profile_text = f"""
╔══════════════════════╗
┃  👑 ПРОФИЛЬ ИГРОКА @{target_user['username'] if target_user['username'] else 'нет'} ┃
╚══════════════════════╝

┌─ 👤 <b>ЛИЧНЫЕ ДАННЫЕ</b>
├ 🏷 Имя: <b>{target_user['name']}</b>
├ 🆔 ID: <code>{target_id}</code>
├ ⭐️ Ранг: {rank_emoji} <b>{rank}</b>
└ 📱 Юзернейм: @{target_user['username'] if target_user['username'] else 'нет'}

┌─ 💰 <b>ФИНАНСЫ</b>
├ 💵 Баланс: <b>{int(bal):,} $</b>
├ 📈 Доход/час: <b>{int(income):,} $</b>

┌─ 🏢 <b>БИЗНЕСЫ [{biz_count}]</b>
{chr(10).join(biz_list) if biz_list else '└ ❌ Нет бизнесов'}

┌─ 🏎 <b>ГАРАЖ [{car_count}]</b>
{chr(10).join(car_list) if car_list else '└ ❌ Нет машин'}
    """
    
    bot.send_photo(uid, photo, caption=profile_text, parse_mode="HTML")

# ========== АВТОСАЛОН С КНОПКАМИ ==========
@bot.message_handler(func=lambda message: message.text == "🏎 Автосалон")
def shop_start(message):
    try:
        car_ids = list(CARS.keys())
        first_car = car_ids[0]
        car = CARS[first_car]
        
        markup = types.InlineKeyboardMarkup(row_width=3)
        btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"car_prev_{first_car}")
        btn_buy = types.InlineKeyboardButton("💳 Купить", callback_data=f"car_buy_{first_car}")
        btn_next = types.InlineKeyboardButton("➡️", callback_data=f"car_next_{first_car}")
        markup.add(btn_prev, btn_buy, btn_next)
        
        text = f"🏎 **АВТОСАЛОН**\n\n🚙 Модель: `{car['name']}`\n💰 Цена: `{car['cost']:,}$`"
        
        bot.send_message(message.chat.id, text, reply_markup=markup, parse_mode="Markdown")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

# ========== МАГАЗИН БИЗНЕСА (С ФОТО) ==========
@bot.message_handler(func=lambda message: message.text == "🏢 Бизнес")
def biz_start(message):
    try:
        biz_ids = list(BIZ.keys())
        first_biz = biz_ids[0]
        biz = BIZ[first_biz]
        
        markup = types.InlineKeyboardMarkup(row_width=3)
        btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"biz_prev_{first_biz}")
        btn_buy = types.InlineKeyboardButton("💳 Купить", callback_data=f"biz_buy_{first_biz}")
        btn_next = types.InlineKeyboardButton("➡️", callback_data=f"biz_next_{first_biz}")
        markup.add(btn_prev, btn_buy, btn_next)
        
        text = f"🏢 **МАГАЗИН БИЗНЕСА**\n\n🏭 Бизнес: `{biz['name']}`\n💰 Цена: `{biz['cost']:,}$`\n📈 Доход: `{biz['inc']:,}$/ч`"
        
        bot.send_photo(message.chat.id, biz['img'], caption=text, reply_markup=markup, parse_mode="Markdown")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

# ========== КАЗИНО (С ФОТО) ==========
@bot.message_handler(func=lambda message: message.text == "🎰 Казино")
def casino_start(message):
    try:
        slot_ids = list(SLOTS.keys())
        first_slot = slot_ids[0]
        slot = SLOTS[first_slot]
        
        markup = types.InlineKeyboardMarkup(row_width=3)
        btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"slot_prev_{first_slot}")
        btn_play = types.InlineKeyboardButton("🎲 Играть", callback_data=f"slot_play_{first_slot}")
        btn_next = types.InlineKeyboardButton("➡️", callback_data=f"slot_next_{first_slot}")
        markup.add(btn_prev, btn_play, btn_next)
        
        text = (f"{slot['emoji']} **КАЗИНО**\n\n"
                f"🎰 Слот: `{slot['name']}`\n"
                f"💰 Ставка: `{slot['bet']:,}$`\n"
                f"🎁 Множитель: `x{slot['mult']}`\n"
                f"📝 {slot['desc']}\n\n"
                f"Шанс выигрыша: 25%")
        
        bot.send_photo(message.chat.id, slot['img'], caption=text, reply_markup=markup, parse_mode="Markdown")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

# ========== КЕЙС СО ВСЕМИ МАШИНАМИ ==========
@bot.message_handler(func=lambda message: message.text == "📦 Кейс")
def case_start(message):
    # Формируем список всех машин для кейса
    cars_list = ""
    for car_id, car in CARS.items():
        cars_list += f"├─ {car['name']}\n"
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📦 Открыть Кейс (3,000,000$)", callback_data="case_open"))
    
    text = f"""
╔═══════════════╗
┃  📦 АВТОКЕЙС  ┃
╚═══════════════╝

🎁 Внутри может быть:
{cars_list}└─ И даже больше!

💰 Цена: <b>3,000,000$</b>
🎲 Шанс выпадения: случайный
    """
    
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=markup)

# ========== ОБРАБОТКА КНОПОК ==========
@bot.callback_query_handler(func=lambda call: True)
def handle_calls(call):
    uid = call.from_user.id
    data = call.data.split('_')
    
    # АВТОСАЛОН
    if data[0] == 'car':
        action = data[1]
        car_id = data[2]
        car_ids = list(CARS.keys())
        current_index = car_ids.index(car_id)
        
        if action == 'prev':
            new_index = (current_index - 1) % len(car_ids)
            new_car_id = car_ids[new_index]
            new_car = CARS[new_car_id]
            
            markup = types.InlineKeyboardMarkup(row_width=3)
            btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"car_prev_{new_car_id}")
            btn_buy = types.InlineKeyboardButton("💳 Купить", callback_data=f"car_buy_{new_car_id}")
            btn_next = types.InlineKeyboardButton("➡️", callback_data=f"car_next_{new_car_id}")
            markup.add(btn_prev, btn_buy, btn_next)
            
            text = f"🏎 **АВТОСАЛОН**\n\n🚙 Модель: `{new_car['name']}`\n💰 Цена: `{new_car['cost']:,}$`"
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                 reply_markup=markup, parse_mode="Markdown")
        
        elif action == 'next':
            new_index = (current_index + 1) % len(car_ids)
            new_car_id = car_ids[new_index]
            new_car = CARS[new_car_id]
            
            markup = types.InlineKeyboardMarkup(row_width=3)
            btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"car_prev_{new_car_id}")
            btn_buy = types.InlineKeyboardButton("💳 Купить", callback_data=f"car_buy_{new_car_id}")
            btn_next = types.InlineKeyboardButton("➡️", callback_data=f"car_next_{new_car_id}")
            markup.add(btn_prev, btn_buy, btn_next)
            
            text = f"🏎 **АВТОСАЛОН**\n\n🚙 Модель: `{new_car['name']}`\n💰 Цена: `{new_car['cost']:,}$`"
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                 reply_markup=markup, parse_mode="Markdown")
        
        elif action == 'buy':
            u = get_user(uid)
            if not u:
                bot.answer_callback_query(call.id, "❌ Ошибка", show_alert=True)
                return
                
            if u['balance'] >= CARS[car_id]['cost']:
                conn = get_db()
                conn.execute(f"UPDATE users SET balance = balance - ?, {car_id} = {car_id} + 1 WHERE id = ?", 
                           (CARS[car_id]['cost'], uid))
                conn.commit()
                conn.close()
                bot.answer_callback_query(call.id, f"✅ {CARS[car_id]['name']} куплена!", show_alert=True)
            else:
                bot.answer_callback_query(call.id, "❌ Недостаточно средств!", show_alert=True)
    
    # БИЗНЕС
    elif data[0] == 'biz':
        action = data[1]
        biz_id = data[2]
        biz_ids = list(BIZ.keys())
        current_index = biz_ids.index(biz_id)
        
        if action == 'prev':
            new_index = (current_index - 1) % len(biz_ids)
        elif action == 'next':
            new_index = (current_index + 1) % len(biz_ids)
        elif action == 'buy':
            u = get_user(uid)
            if not u:
                bot.answer_callback_query(call.id, "❌ Ошибка", show_alert=True)
                return
                
            if u['balance'] >= BIZ[biz_id]['cost']:
                conn = get_db()
                conn.execute(f"UPDATE users SET balance = balance - ?, {biz_id} = {biz_id} + 1 WHERE id = ?", 
                           (BIZ[biz_id]['cost'], uid))
                conn.commit()
                conn.close()
                bot.answer_callback_query(call.id, f"✅ {BIZ[biz_id]['name']} куплен!", show_alert=True)
            else:
                bot.answer_callback_query(call.id, "❌ Недостаточно средств!", show_alert=True)
            return
        
        new_biz_id = biz_ids[new_index]
        new_biz = BIZ[new_biz_id]
        
        markup = types.InlineKeyboardMarkup(row_width=3)
        btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"biz_prev_{new_biz_id}")
        btn_buy = types.InlineKeyboardButton("💳 Купить", callback_data=f"biz_buy_{new_biz_id}")
        btn_next = types.InlineKeyboardButton("➡️", callback_data=f"biz_next_{new_biz_id}")
        markup.add(btn_prev, btn_buy, btn_next)
        
        text = f"🏢 **МАГАЗИН БИЗНЕСА**\n\n🏭 Бизнес: `{new_biz['name']}`\n💰 Цена: `{new_biz['cost']:,}$`\n📈 Доход: `{new_biz['inc']:,}$/ч`"
        
        try:
            bot.edit_message_media(
                media=types.InputMediaPhoto(new_biz['img'], caption=text, parse_mode="Markdown"),
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=markup
            )
        except:
            bot.answer_callback_query(call.id)
    
    # КАЗИНО
    elif data[0] == 'slot':
        action = data[1]
        slot_id = data[2]
        slot_ids = list(SLOTS.keys())
        current_index = slot_ids.index(slot_id)
        
        if action in ['prev', 'next']:
            if action == 'prev':
                new_index = (current_index - 1) % len(slot_ids)
            else:
                new_index = (current_index + 1) % len(slot_ids)
            
            new_slot_id = slot_ids[new_index]
            new_slot = SLOTS[new_slot_id]
            
            markup = types.InlineKeyboardMarkup(row_width=3)
            btn_prev = types.InlineKeyboardButton("⬅️", callback_data=f"slot_prev_{new_slot_id}")
            btn_play = types.InlineKeyboardButton("🎲 Играть", callback_data=f"slot_play_{new_slot_id}")
            btn_next = types.InlineKeyboardButton("➡️", callback_data=f"slot_next_{new_slot_id}")
            markup.add(btn_prev, btn_play, btn_next)
            
            text = (f"{new_slot['emoji']} **КАЗИНО**\n\n"
                    f"🎰 Слот: `{new_slot['name']}`\n"
                    f"💰 Ставка: `{new_slot['bet']:,}$`\n"
                    f"🎁 Множитель: `x{new_slot['mult']}`\n"
                    f"📝 {new_slot['desc']}\n\n"
                    f"Шанс выигрыша: 25%")
            
            try:
                bot.edit_message_media(
                    media=types.InputMediaPhoto(new_slot['img'], caption=text, parse_mode="Markdown"),
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=markup
                )
            except:
                bot.answer_callback_query(call.id)
        
        elif action == 'play':
            collect_profit(uid)
            u = get_user(uid)
            slot = SLOTS[slot_id]
            
            if u['balance'] >= slot['bet']:
                win = random.random() < 0.25
                if win:
                    win_amount = slot['bet'] * slot['mult']
                    p = win_amount - slot['bet']
                    result_text = f"🎉 ДЖЕКПОТ! +{win_amount:,}$ (x{slot['mult']})"
                else:
                    p = -slot['bet']
                    result_text = f"💀 Проигрыш -{slot['bet']:,}$"
                
                conn = get_db()
                conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (p, uid))
                conn.commit()
                conn.close()
                
                msg = bot.send_message(uid, "🎲 Крутим слот...\n[⬜️⬜️⬜️]")
                time.sleep(0.25)
                bot.edit_message_text("🎲 Крутим слот...\n[🟩⬜️⬜️]", uid, msg.message_id)
                time.sleep(0.25)
                bot.edit_message_text("🎲 Крутим слот...\n[🟩🟩⬜️]", uid, msg.message_id)
                time.sleep(0.25)
                bot.edit_message_text(result_text, uid, msg.message_id)
            else:
                bot.answer_callback_query(call.id, "❌ Недостаточно средств!", show_alert=True)
    
    # КЕЙС
    elif data[0] == 'case' and data[1] == 'open':
        collect_profit(uid)
        u = get_user(uid)
        price = 3000000
        
        if u['balance'] >= price:
            conn = get_db()
            conn.execute("UPDATE users SET balance=balance-? WHERE id=?", (price, uid))
            conn.commit()
            conn.close()
            
            msg = bot.send_message(uid, "📦 Крутим кейс...\n[⬜️⬜️⬜️⬜️⬜️⬜️⬜️]")
            time.sleep(0.25)
            bot.edit_message_text("📦 Крутим кейс...\n[🟩🟩⬜️⬜️⬜️⬜️⬜️]", uid, msg.message_id)
            time.sleep(0.25)
            bot.edit_message_text("📦 Крутим кейс...\n[🟩🟩🟩🟩⬜️⬜️⬜️]", uid, msg.message_id)
            time.sleep(0.25)
            bot.edit_message_text("📦 Крутим кейс...\n[🟩🟩🟩🟩🟩⬜️⬜️]", uid, msg.message_id)
            time.sleep(0.25)
            bot.edit_message_text("📦 Крутим кейс...\n[🟩🟩🟩🟩🟩🟩🟩]", uid, msg.message_id)
            time.sleep(0.1)
        
            win_k = random.choice(list(CARS.keys()))
            win_car = CARS[win_k]
            
            conn = get_db()
            conn.execute(f"UPDATE users SET {win_k}={win_k}+1 WHERE id=?", (uid,))
            conn.commit()
            conn.close()
            
            bot.edit_message_text(f"🎁 **ТВОЙ ПРИЗ:**\n{win_car['name']}!", uid, msg.message_id, parse_mode="Markdown")
        else:
            bot.answer_callback_query(call.id, "❌ Мало денег!", show_alert=True)

# ========== КОМАНДЫ АДМИНОВ ==========
@bot.message_handler(commands=['promo'])
def create_promo(message):
    if message.from_user.id not in ADMIN_IDS:
        bot.reply_to(message, "❌ У вас нет прав администратора!")
        return
    try:
        parts = message.text.split()
        if len(parts) < 4:
            bot.reply_to(message, "⚠️ Ошибка! Нужно: /promo КОД СУММА КОЛ-ВО\nПример: /promo GIFT100 50000 10")
            return
            
        c_code = parts[1].upper()
        c_prize = int(parts[2])
        c_uses = int(parts[3])
        
        conn = get_db()
        conn.execute("INSERT INTO promos (code, prize, uses) VALUES (?, ?, ?)", (c_code, c_prize, c_uses))
        conn.commit()
        conn.close()
        
        bot.reply_to(message, f"✅ Промокод '{c_code}' на {c_prize:,}$ ({c_uses} шт) создан!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['msg'])
def broadcast_msg(message):
    if message.from_user.id not in ADMIN_IDS:
        bot.reply_to(message, "❌ У вас нет прав администратора!")
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "⚠️ Ошибка! Нужно: /msg ТЕКСТ РАССЫЛКИ\nПример: /msg Всем привет! Новый бонус!")
        return
    
    broadcast_text = parts[1]
    
    # Просим подтверждение текстом
    bot.reply_to(message, f"📢 Подтвердите рассылку:\n\n{broadcast_text}\n\n"
                         f"❗️ Для подтверждения отправьте: ДА\n"
                         f"❌ Для отмены отправьте: НЕТ")
    
    # Сохраняем текст рассылки для следующего шага
    bot.register_next_step_handler(message, confirm_broadcast, broadcast_text)

def confirm_broadcast(message, broadcast_text):
    uid = message.chat.id
    
    if message.text.upper() == "ДА":
        conn = get_db()
        users = conn.execute("SELECT id FROM users").fetchall()
        conn.close()
        
        status_msg = bot.send_message(uid, f"🚀 Начинаю рассылку на {len(users)} пользователей...")
        
        count = 0
        err = 0
        for user in users:
            try:
                bot.send_message(user['id'], broadcast_text)
                count += 1
                time.sleep(0.05)
            except:
                err += 1
        
        bot.edit_message_text(f"✅ Рассылка завершена!\n📥 Доставлено: {count}\n❌ Ошибок: {err}", 
                            uid, status_msg.message_id)
    else:
        bot.send_message(uid, "❌ Рассылка отменена")

@bot.message_handler(commands=['vaip'])
def vaip_command(message):
    if message.from_user.id not in ADMIN_IDS:
        bot.reply_to(message, "❌ У вас нет прав администратора!")
        return
    
    # Просим подтверждение текстом
    bot.reply_to(message, "⚠️ ВНИМАНИЕ! Это действие сбросит ВСЮ статистику ВСЕХ игроков:\n"
                         "• Баланс станет 1000$\n"
                         "• Все бизнесы будут удалены\n"
                         "• Все машины будут удалены\n"
                         "• Доход обнулится\n"
                         "• Время последнего сбора сбросится\n\n"
                         "❗️ Для подтверждения сброса отправьте: СБРОСИТЬ ВСЁ\n"
                         "❌ Для отмены отправьте: ОТМЕНА")
    
    bot.register_next_step_handler(message, confirm_vaip)

def confirm_vaip(message):
    uid = message.chat.id
    
    if uid not in ADMIN_IDS:
        return
    
    if message.text.upper() == "СБРОСИТЬ ВСЁ":
        try:
            conn = get_db()
            
            # Получаем текущее время
            now = int(time.time())
            
            # Получаем список всех колонок
            columns = conn.execute("PRAGMA table_info(users)").fetchall()
            column_names = [col['name'] for col in columns if col['name'] not in ['id', 'name', 'username', 'referrer_id']]
            
            # Формируем SQL запрос
            set_clause = []
            values = []
            
            for col in column_names:
                if col == 'balance':
                    set_clause.append(f"{col} = 1000")
                elif col == 'last_collect':
                    set_clause.append(f"{col} = ?")
                    values.append(now)
                elif col == 'last_bonus':
                    set_clause.append(f"{col} = 0")
                else:
                    set_clause.append(f"{col} = 0")
            
            sql = f"UPDATE users SET {', '.join(set_clause)} WHERE 1=1"
            
            conn.execute(sql, values)
            conn.commit()
            conn.close()
            
            bot.send_message(uid, "✅ Ваип выполнен! Все данные всех игроков полностью сброшены!")
            
            # Уведомление другим админам
            for admin_id in ADMIN_IDS:
                if admin_id != uid:
                    try:
                        bot.send_message(admin_id, f"⚠️ Админ {uid} выполнил полный сброс данных (VAIP)")
                    except:
                        pass
                        
        except Exception as e:
            bot.send_message(uid, f"❌ Ошибка при ваипе: {e}")
    else:
        bot.send_message(uid, "❌ Ваип отменен")
# ========== ОСТАЛЬНЫЕ КНОПКИ ==========
@bot.message_handler(func=lambda message: True)
def handle_other(message):
    uid = message.chat.id
    bal = collect_profit(uid)
    u = get_user(uid)
    
    if not u:
        return
    
    if message.text == "🤝 Рефы":
        ref_link = f"https://t.me/{BOT_USERNAME}?start={uid}"
        conn = get_db()
        count = conn.execute("SELECT COUNT(*) as cnt FROM users WHERE referrer_id = ?", (uid,)).fetchone()['cnt']
        conn.close()
        
        ref_text = f"""
╔═══════════════╗
┃  🤝 РЕФЕРАЛЫ  ┃
╚═══════════════╝

┌─ 📊 СТАТИСТИКА
├ 👥 Приглашено: <b>{count} чел.</b>
├ 💰 Бонус за друга: <b>15,000$</b>
└ 🔗 Твоя ссылка:
<code>{ref_link}</code>

✨ Приглашай друзей и получай бонусы!
        """
        bot.send_message(uid, ref_text, parse_mode="HTML")
    
    elif message.text == "💸 Перевод":
        trans_text = """
╔═══════════════╗
┃  💸 ПЕРЕВОД   ┃
╚═══════════════╝

📝 <b>Формат:</b>
<code>Отправить @username сумма</code>
или
<code>Отправить ID сумма</code>

Пример:
<code>Отправить @durov 50000</code>
        """
        bot.send_message(uid, trans_text, parse_mode="HTML")
    
    elif message.text.lower().startswith("Отправить"):
        try:
            parts = message.text.split()
            target_raw = parts[1]
            amt = int(parts[2])
            
            target = get_user(int(target_raw)) if target_raw.isdigit() else get_user_by_nick(target_raw)
            
            if target and 0 < amt <= bal and target['id'] != uid:
                conn = get_db()
                conn.execute("UPDATE users SET balance=balance-? WHERE id=?", (amt, uid))
                conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (amt, target['id']))
                conn.commit()
                conn.close()
                bot.send_message(uid, f"✅ Отправлено {amt:,}$!")
                bot.send_message(target['id'], f"💰 Вам перевели {amt:,}$ от @{u['username']}!")
            else:
                bot.send_message(uid, "❌ Ошибка перевода")
        except:
            bot.send_message(uid, "⚠️ Ошибка формата. Используй: отправить @user сумма")
    
    elif message.text == "⚒ Работа":
        phrases = [
            "👨‍🏭 Ты сварил идеальный шов!",
            "⚡️ Электрод не прилип - ты профи!",
            "🔧 Починил сломанный аппарат!",
            "🦾 Отработал смену как титан!",
            "🔥 Ты выполнил план на 200%!"
        ]
        earn = random.randint(1, 16)
        conn = get_db()
        conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (earn, uid))
        conn.commit()
        conn.close()
        bot.send_message(uid, f"{random.choice(phrases)}\n💰 Зарплата: +{earn}$")
    
    elif message.text == "🎁 Бонус":
        now = int(time.time())
        wait = 3 * 3600
        if now - u['last_bonus'] < wait:
            rem = wait - (now - u['last_bonus'])
            hours = rem // 3600
            minutes = (rem % 3600) // 60
            bot.send_message(uid, f"⏳ Бонус через {hours}ч. {minutes}мин.")
        else:
            prize = random.randint(1000, 5000)
            conn = get_db()
            conn.execute("UPDATE users SET balance=balance+?, last_bonus=? WHERE id=?", (prize, now, uid))
            conn.commit()
            conn.close()
            bot.send_message(uid, f"🎁 Бонус: +{prize:,}$")
    
    elif message.text == "🏆 Топ":
        conn = get_db()
        top = conn.execute("SELECT id, name, username, balance FROM users ORDER BY balance DESC LIMIT 10").fetchall()
        conn.close()
        
        top_text = "╔═══════════════╗\n┃  🏆 ТОП 10   ┃\n╚═══════════════╝\n\n"
        for i, row in enumerate(top, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "📌"
            username_display = f" (@{row['username']})" if row['username'] else ""
            top_text += f"{medal} {i}.{row['name']}{username_display}\n"
            top_text += f"   💰 {int(row['balance']):,}$\n"
            top_text += f"   🆔 {row['id']}\n\n"
        
        bot.send_message(uid, top_text)
    
    elif message.text == "🎫 Промо":
        msg = bot.send_message(uid, "📝 Введите промокод:")
        bot.register_next_step_handler(msg, use_promo)

def use_promo(message):
    uid = message.chat.id
    code = message.text.strip().upper()
    conn = get_db()
    
    used = conn.execute("SELECT * FROM used_promos WHERE user_id = ? AND code = ?", (uid, code)).fetchone()
    if used:
        conn.close()
        bot.send_message(uid, "❌ Вы уже активировали этот промокод!")
        return
    
    promo = conn.execute("SELECT * FROM promos WHERE code = ?", (code,)).fetchone()
    if promo and promo['uses'] > 0:
        conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (promo['prize'], uid))
        conn.execute("INSERT INTO used_promos (user_id, code) VALUES (?, ?)", (uid, code))
        
        if promo['uses'] <= 1: 
            conn.execute("DELETE FROM promos WHERE code=?", (code,))
        else: 
            conn.execute("UPDATE promos SET uses=uses-1 WHERE code=?", (code,))
        
        conn.commit()
        conn.close()
        bot.send_message(uid, f"✅ Успешно! +{promo['prize']:,}$")
    else:
        conn.close()
        bot.send_message(uid, "❌ Код не найден или закончился.")

# Функция для безопасного запуска
def safe_bot_polling():
    while True:
        try:
            print("🚀 Бот с КРУТЫМ профилем и стартом запущен!")
            bot.infinity_polling(timeout=60, long_polling_timeout=60)
        except (ConnectionError, ReadTimeout) as e:
            print(f"⚠️ Ошибка соединения: {e}")
            print("🔄 Перезапуск через 5 секунд...")
            time.sleep(5)
        except Exception as e:
            print(f"❌ Критическая ошибка: {e}")
            print("🔄 Перезапуск через 10 секунд...")
            time.sleep(10)

if __name__ == '__main__':
    safe_bot_polling()