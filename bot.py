import os
import logging
from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from PIL import Image, ImageDraw, ImageFont
import requests

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Путь к временным файлам
TEMP_IMAGE = 'temp_image.jpg'
WATERMARK_FONT = 'Jura.ttf'  # Нужно заранее скачать и положить в папку с ботом

def start(update: Update, context: CallbackContext) -> None:
    """Отправляет приветственное сообщение при команде /start"""
    update.message.reply_text(
        'Привет! Отправь мне фото, и я добавлю водяной знак "Молодежь Ковылкино" внизу по центру.\n'
        'Затем ты сможешь скачать обработанное изображение.'
    )

def add_watermark(photo_path: str) -> str:
    """Добавляет водяной знак на изображение"""
    # Открываем изображение
    image = Image.open(photo_path)
    
    # Создаем объект для рисования
    draw = ImageDraw.Draw(image)
    
    try:
        # Пытаемся загрузить шрифт Jura (размер 5% от высоты изображения)
        font_size = int(image.height * 0.05)
        font = ImageFont.truetype(WATERMARK_FONT, font_size)
    except:
        # Если шрифт не найден, используем стандартный
        font_size = int(image.height * 0.05)
        font = ImageFont.load_default()
        logger.warning(f"Шрифт {WATERMARK_FONT} не найден, используется стандартный")
    
    # Текст водяного знака
    watermark_text = "Молодежь Ковылкино"
    
    # Рассчитываем положение текста (внизу по центру)
    text_width = draw.textlength(watermark_text, font=font)
    x = (image.width - text_width) / 2
    y = image.height - font_size - 20  # Отступ 20 пикселей от нижнего края
    
    # Добавляем текст (белый с черной обводкой для лучшей читаемости)
    draw.text((x-1, y-1), watermark_text, (0, 0, 0), font=font)
    draw.text((x+1, y-1), watermark_text, (0, 0, 0), font=font)
    draw.text((x-1, y+1), watermark_text, (0, 0, 0), font=font)
    draw.text((x+1, y+1), watermark_text, (0, 0, 0), font=font)
    draw.text((x, y), watermark_text, (255, 255, 255), font=font)
    
    # Сохраняем изображение
    output_path = 'watermarked_' + os.path.basename(photo_path)
    image.save(output_path)
    
    return output_path

def handle_photo(update: Update, context: CallbackContext) -> None:
    """Обрабатывает полученное фото"""
    # Получаем информацию о фото
    photo_file = update.message.photo[-1].get_file()
    
    # Скачиваем фото
    photo_file.download(TEMP_IMAGE)
    
    # Добавляем водяной знак
    try:
        output_path = add_watermark(TEMP_IMAGE)
        
        # Отправляем обработанное фото
        with open(output_path, 'rb') as photo:
            update.message.reply_photo(photo, caption="Ваше фото с водяным знаком готово!")
        
        # Удаляем временные файлы
        os.remove(TEMP_IMAGE)
        os.remove(output_path)
    except Exception as e:
        logger.error(f"Ошибка при обработке фото: {e}")
        update.message.reply_text("Произошла ошибка при обработке фото. Попробуйте еще раз.")

def main() -> None:
    """Запуск бота"""
    # Замените 'YOUR_BOT_TOKEN' на токен вашего бота
    updater = Updater("YOUR_BOT_TOKEN", use_context=True)
    
    # Получаем диспетчер для регистрации обработчиков
    dp = updater.dispatcher
    
    # Регистрируем обработчики команд
    dp.add_handler(CommandHandler("start", start))
    
    # Регистрируем обработчик фото
    dp.add_handler(MessageHandler(Filters.photo & ~Filters.command, handle_photo))
    
    # Запускаем бота
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
