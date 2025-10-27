import telebot
from telebot import types
import os

# Настройки бота
BOT_TOKEN = '8379179520:AAEtv98Du5kOERtzLAuljEJ70dz9BeTk8Gg'  # Замените на токен вашего бота
OWNER_CHAT_ID = '5395109783'  # Замените на ваш ID в Telegram
CHANNEL_URL = 'https://t.me/feerlessrunner_bio'  # Замените на ссылку вашего канала
WELCOME_IMAGE = 'welcome.png'  # Название файла с картинкой в папке с ботом

# Инициализация бота
bot = telebot.TeleBot(BOT_TOKEN)

# Словарь для хранения состояний пользователей
user_states = {}

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = """
🤖 Добро пожаловать в бот поддержки!

Этот бот создан для помощи пользователям, которые столкнулись со спам-блоком и не могут связаться со мной напрямую.

Выберите одну из опций ниже:
    """
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    btn1 = types.KeyboardButton('👤 My bio')
    btn2 = types.KeyboardButton('🚨 Сообщить о СБ')
    btn3 = types.KeyboardButton('✉️ Написать сообщение')
    markup.add(btn1, btn2, btn3)
    
    # Проверяем существует ли файл с картинкой
    if os.path.exists(WELCOME_IMAGE):
        try:
            # Отправляем локальную картинку с подписью
            with open(WELCOME_IMAGE, 'rb') as photo:
                bot.send_photo(
                    message.chat.id, 
                    photo, 
                    caption=welcome_text,
                    reply_markup=markup
                )
        except Exception as e:
            print(f"Ошибка при отправке изображения: {e}")
            # Если не удалось отправить изображение, отправляем только текст
            bot.send_message(message.chat.id, welcome_text, reply_markup=markup)
    else:
        # Если файл не существует, отправляем только текст
        print(f"Файл {WELCOME_IMAGE} не найден")
        bot.send_message(message.chat.id, welcome_text, reply_markup=markup)

# Обработчик кнопки "My bio"
@bot.message_handler(func=lambda message: message.text == '👤 My bio')
def show_bio(message):
    # Создаем inline-кнопку для перехода в канал
    markup = types.InlineKeyboardMarkup()
    channel_button = types.InlineKeyboardButton('Перейти в канал 👤', url=CHANNEL_URL)
    markup.add(channel_button)
    
    bot.send_message(
        message.chat.id, 
        "Нажмите на кнопку ниже, чтобы перейти в мой канал и узнать больше обо мне:",
        reply_markup=markup
    )

# Обработчик кнопки "Сообщить о СБ"
@bot.message_handler(func=lambda message: message.text == '🚨 Сообщить о СБ')
def report_spam_block(message):
    user = message.from_user
    user_info = f"""
🚨 Новое уведомление о спам-блоке!

Пользователь хочет связаться с вами:
👤 Имя: {user.first_name or 'Не указано'}
📛 Фамилия: {user.last_name or 'Не указано'}
🔖 Username: @{user.username or 'Не указан'}
🆔 ID: {user.id}
    """
    
    try:
        # Отправляем уведомление владельцу
        bot.send_message(OWNER_CHAT_ID, user_info)
        
        # Уведомляем пользователя
        success_text = "✅ Ваша заявка успешно передана! Владелец бота свяжется с вами в ближайшее время."
        bot.send_message(message.chat.id, success_text)
        
    except Exception as e:
        error_text = "❌ Произошла ошибка при отправке заявки. Пожалуйста, попробуйте позже."
        bot.send_message(message.chat.id, error_text)
        print(f"Ошибка: {e}")

# Обработчик кнопки "Написать сообщение"
@bot.message_handler(func=lambda message: message.text == '✉️ Написать сообщение')
def start_message_mode(message):
    instruction_text = """
📝 Режим написания сообщения

Пожалуйста, напишите ваше сообщение, и я сразу перешлю его владельцу бота.

(Вы можете отправить текст, фото, видео или документ)
    """
    
    # Устанавливаем состояние пользователя в режим ожидания сообщения
    user_states[message.from_user.id] = 'waiting_for_message'
    
    # Создаем клавиатуру с кнопкой отмены
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    cancel_btn = types.KeyboardButton('❌ Отменить отправку')
    markup.add(cancel_btn)
    
    bot.send_message(message.chat.id, instruction_text, reply_markup=markup)

# Обработчик кнопки отмены
@bot.message_handler(func=lambda message: message.text == '❌ Отменить отправку')
def cancel_message(message):
    if message.from_user.id in user_states:
        user_states[message.from_user.id] = None
    
    # Возвращаем основное меню
    send_welcome(message)

# Обработчик текстовых сообщений (когда пользователь в режиме написания)
@bot.message_handler(content_types=['text'])
def handle_user_message(message):
    user_id = message.from_user.id
    
    # Пропускаем команды и кнопки
    if message.text in ['👤 My bio', '🚨 Сообщить о СБ', '✉️ Написать сообщение', '❌ Отменить отправку']:
        return
    
    # Проверяем, находится ли пользователь в режиме ожидания сообщения
    if user_id in user_states and user_states[user_id] == 'waiting_for_message':
        user = message.from_user
        message_to_owner = f"""
✉️ Новое сообщение от пользователя:

👤 От: {user.first_name or 'Не указано'} {user.last_name or ''}
🔖 Username: @{user.username or 'Не указан'}
🆔 ID: {user.id}

📄 Сообщение:
{message.text}
        """
        
        try:
            # Отправляем сообщение владельцу
            bot.send_message(OWNER_CHAT_ID, message_to_owner)
            
            # Уведомляем пользователя об успешной отправке
            bot.send_message(
                message.chat.id, 
                "✅ Ваше сообщение успешно отправлено! Владелец бота ответит вам в ближайшее время."
            )
            
            # Сбрасываем состояние пользователя
            user_states[user_id] = None
            
            # Возвращаем основное меню
            send_welcome(message)
            
        except Exception as e:
            bot.send_message(
                message.chat.id, 
                "❌ Произошла ошибка при отправке сообщения. Пожалуйста, попробуйте позже."
            )
            print(f"Ошибка: {e}")

# Обработчик медиа-сообщений (фото, видео, документы)
@bot.message_handler(content_types=['photo', 'video', 'document', 'audio', 'voice'])
def handle_media_message(message):
    user_id = message.from_user.id
    
    if user_id in user_states and user_states[user_id] == 'waiting_for_message':
        user = message.from_user
        caption = message.caption or "Без описания"
        
        media_info = f"""
📎 Медиа-сообщение от пользователя:

👤 От: {user.first_name or 'Не указано'} {user.last_name or ''}
🔖 Username: @{user.username or 'Не указан'}
🆔 ID: {user.id}

📝 Описание: {caption}
        """
        
        try:
            # Пересылаем медиа владельцу
            if message.photo:
                bot.send_photo(OWNER_CHAT_ID, message.photo[-1].file_id, caption=media_info)
            elif message.video:
                bot.send_video(OWNER_CHAT_ID, message.video.file_id, caption=media_info)
            elif message.document:
                bot.send_document(OWNER_CHAT_ID, message.document.file_id, caption=media_info)
            elif message.audio:
                bot.send_audio(OWNER_CHAT_ID, message.audio.file_id, caption=media_info)
            elif message.voice:
                bot.send_voice(OWNER_CHAT_ID, message.voice.file_id, caption=media_info)
            
            # Уведомляем пользователя
            bot.send_message(
                message.chat.id, 
                "✅ Ваше сообщение успешно отправлено!"
            )
            
            # Сбрасываем состояние
            user_states[user_id] = None
            
            # Возвращаем основное меню
            send_welcome(message)
            
        except Exception as e:
            bot.send_message(
                message.chat.id, 
                "❌ Ошибка при отправке сообщения."
            )
            print(f"Ошибка: {e}")

# Обработчик любых других сообщений
@bot.message_handler(func=lambda message: True)
def handle_other_messages(message):
    # Если пользователь не в режиме ожидания, показываем стартовое меню
    if message.from_user.id not in user_states or user_states[message.from_user.id] != 'waiting_for_message':
        send_welcome(message)

# Запуск бота
if __name__ == "__main__":
    print("Бот запущен и готов к работе...")
    bot.infinity_polling()