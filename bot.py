import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from dotenv import load_dotenv
import os
import logging
from datetime import datetime

# Токен вашего бота (получите у @BotFather)
load_dotenv()
TOKEN = os.environ["TG_BOT_TOKEN"]

logger = logging.getLogger(__name__)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),  # Запись в файл
        logging.StreamHandler()  # Вывод в консоль
    ]
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    
    # Получаем данные пользователя
    user_id = user.id
    first_name = user.first_name
    last_name = user.last_name or ""
    username = user.username or "отсутствует"
    
    # Формируем ответ
    message = (
        f"👋 Привет, {first_name}!\n\n"
        f"📊 Информация о вас:\n"
        f"🆔 Ваш ID: <code>{user_id}</code>\n"
        f"👤 Имя: {first_name} {last_name}\n"
        f"📝 Username: @{username}\n"
        f"🔗 Ссылка: <a href='tg://user?id={user_id}'>Перейти в профиль</a>"
    )
    
    logger.info(message)
    
    await update.message.reply_text(message, parse_mode="HTML")

async def show_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает ID пользователя и чата"""
    user = update.effective_user
    chat = update.effective_chat
    
    user_id = user.id
    chat_id = chat.id
    chat_type = chat.type
    
    message = (
        f"📌 Ваш ID: <code>{user_id}</code>\n"
        f"💬 ID чата: <code>{chat_id}</code>\n"
        f"📁 Тип чата: {chat_type}\n\n"
        f"<i>Отправьте любое сообщение, чтобы узнать ID отправителя</i>"
    )
    
    await update.message.reply_text(message, parse_mode="HTML")

async def get_message_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает ID пользователя, отправившего сообщение"""
    user = update.effective_user
    message = update.message
    
    response_msg = (f"✉️ Сообщение от: {user.first_name}\n"
        f"🆔 ID отправителя: <code>{user.id}</code>\n"
        f"📝 ID сообщения: <code>{message.message_id}</code>")

    logger.info(response_msg)

    response = (response_msg)
    
    await update.message.reply_text(response, parse_mode="HTML")

async def forward_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отвечает на пересланное сообщение с ID оригинального отправителя"""
    message = update.message
    
    if message.forward_origin:
        # Для новых версий библиотеки
        if hasattr(message.forward_origin, 'sender_user'):
            original_user = message.forward_origin.sender_user
            original_id = original_user.id
            original_name = original_user.first_name
            
            response = f"🔄 Пересланное сообщение от {original_name}\n🆔 ID: <code>{original_id}</code>"
            await update.message.reply_text(response, parse_mode="HTML")
        else:
            await update.message.reply_text("❌ Не удалось определить ID оригинального отправителя")
    elif message.forward_from:
        # Для старых версий
        original_user = message.forward_from
        response = (
            f"🔄 Переслано от: {original_user.first_name}\n"
            f"🆔 ID отправителя: <code>{original_user.id}</code>"
        )
        await update.message.reply_text(response, parse_mode="HTML")
    else:
        await update.message.reply_text("ℹ️ Это сообщение не было переслано")

def main():
    """Запуск бота"""
    # Создаем приложение
    application = Application.builder().token(TOKEN).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("id", show_id))
    
    # Обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_message_id))
    
    # Обработчик пересланных сообщений
    application.add_handler(MessageHandler(filters.FORWARDED, forward_id))
    
    # Запускаем бота
    print("Бот запущен...")
    
      # Логируем запуск бота
    logger.info("🚀 Бот успешно запущен!")
    logger.info(f"📅 Время запуска: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()