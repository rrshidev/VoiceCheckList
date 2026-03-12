import os
import asyncio
import logging
from typing import Optional
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message, Voice, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from dotenv import load_dotenv

from database import Database
from stt import SpeechToText

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Состояния для FSM
class ChecklistStates(StatesGroup):
    waiting_for_voice = State()

class VoiceChecklistBot:
    def __init__(self):
        self.bot = Bot(token=os.getenv('BOT_TOKEN'))
        self.dp = Dispatcher()
        self.db = Database(os.getenv('DB_PATH', 'checklist.db'))
        
        # Инициализация STT (проверяем наличие модели)
        self.stt = None
        model_path = os.getenv('MODEL_PATH', 'models/vosk-model-small-ru-0.22')
        if os.path.exists(model_path):
            try:
                self.stt = SpeechToText(model_path)
                logger.info(f"Модель распознавания речи загружена из {model_path}")
            except Exception as e:
                logger.error(f"Ошибка загрузки модели: {e}")
        else:
            logger.warning(f"Модель не найдена по пути: {model_path}")
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Настройка обработчиков"""
        self.dp.message(Command("start"))(self.cmd_start)
        self.dp.message(Command("help"))(self.cmd_help)
        self.dp.message(Command("mylists"))(self.cmd_my_lists)
        self.dp.message(F.voice)(self.handle_voice)
        self.dp.message(F.text)(self.handle_text)
        self.dp.callback_query(F.data.startswith("toggle_"))(self.toggle_item)
        self.dp.callback_query(F.data.startswith("show_"))(self.show_checklist)
    
    async def cmd_start(self, message: Message):
        """Обработчик команды /start"""
        user_id = self.db.add_user(message.from_user.id, message.from_user.username)
        
        welcome_text = """
🎤 **Добро пожаловать в голосовой чек-лист бот!**

Я помогу вам создавать чек-листы голосом. Просто отправьте мне голосовое сообщение с перечислением того, что нужно сделать, и я превращу это в красивый список с галочками.

**Что я умею:**
📝 Создавать чек-листы из голосовых сообщений
✅ Отмечать выполненные пункты
📋 Показывать ваши последние чек-листы

**Команды:**
/start - Показать это сообщение
/help - Помощь
/mylists - Мои чек-листы

**Как использовать:**
1. Запишите голосовое с перечислением продуктов или дел
2. Отправьте его мне
3. Готово! У вас есть чек-лист с галочками

Попробуйте отправить голосовое сообщение! 🎤
        """
        
        await message.answer(welcome_text, parse_mode="Markdown")
    
    async def cmd_help(self, message: Message):
        """Обработчик команды /help"""
        help_text = """
📖 **Справка по использованию бота**

**Создание чек-листа:**
🎤 Отправьте голосовое сообщение с перечислением пунктов
Например: "Купить молоко, хлеб, яйца и сыр"

**Текстовый формат:**
Вы также можете отправить текстовое сообщение с перечислением через запятую

**Управление чек-листом:**
✅ Нажимайте на пункты чтобы отметить их выполненными
📋 Команда /mylists покажет ваши последние чек-листы

**Советы:**
• Говорите четко и разделяйте пункты паузами
• Можно использовать запятые, "и", "а также" как разделители
• После распознавания вы можете отредактировать пункты

**Пример фразы для голосового:**
"Нужно купить молоко, хлеб, яйца, сыр и ещё апельсины"
        """
        
        await message.answer(help_text, parse_mode="Markdown")
    
    async def cmd_my_lists(self, message: Message):
        """Показать чек-листы пользователя"""
        user_id = self.db.add_user(message.from_user.id, message.from_user.username)
        checklists = self.db.get_user_checklists(user_id)
        
        if not checklists:
            await message.answer("У вас пока нет сохраненных чек-листов. Отправьте голосовое сообщение чтобы создать первый!")
            return
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[])
        for checklist in checklists:
            keyboard.inline_keyboard.append([
                InlineKeyboardButton(
                    text=f"📋 {checklist['title']}",
                    callback_data=f"show_{checklist['id']}"
                )
            ])
        
        await message.answer("📋 **Ваши чек-листы:**", reply_markup=keyboard, parse_mode="Markdown")
    
    async def handle_voice(self, message: Message, state: FSMContext):
        """Обработка голосового сообщения"""
        if not self.stt:
            await message.answer("❌ Модель распознавания речи не загружена. Пожалуйста, скачайте модель Vosk.")
            return
        
        await message.answer("🔄 Обрабатываю голосовое сообщение...")
        
        try:
            # Скачиваем голосовое сообщение
            voice = message.voice
            file_info = await self.bot.get_file(voice.file_id)
            downloaded_file = await self.bot.download_file(file_info.file_path)
            
            # Сохраняем временный файл
            temp_path = f"temp_voice_{message.from_user.id}.ogg"
            with open(temp_path, "wb") as f:
                f.write(downloaded_file.getvalue())
            
            # Распознаем речь
            recognized_text = self.stt.recognize_audio(temp_path)
            
            # Удаляем временный файл
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            if not recognized_text:
                await message.answer("❌ Не удалось распознать речь. Попробуйте еще раз, говоря более четко.")
                return
            
            # Обрабатываем распознанный текст
            await self._process_checklist_text(message, recognized_text)
            
        except Exception as e:
            logger.error(f"Ошибка обработки голосового сообщения: {e}")
            await message.answer("❌ Произошла ошибка при обработке голосового сообщения. Попробуйте еще раз.")
    
    async def handle_text(self, message: Message):
        """Обработка текстового сообщения"""
        text = message.text.strip()
        
        # Проверяем, это команда или текст для чек-листа
        if text.startswith('/'):
            return  # Команды обрабатываются отдельно
        
        await self._process_checklist_text(message, text)
    
    async def _process_checklist_text(self, message: Message, text: str):
        """Обработка текста для создания чек-листа"""
        if not self.stt:
            # Если STT не доступен, используем простое разделение
            items = [item.strip() for item in text.replace('\n', ',').split(',') if item.strip()]
        else:
            items = self.stt.parse_checklist_items(text)
        
        if not items:
            await message.answer("❌ Не удалось извлечь пункты из сообщения. Попробуйте сформулировать иначе.")
            return
        
        # Создаем чек-лист
        user_id = self.db.add_user(message.from_user.id, message.from_user.username)
        checklist_id = self.db.create_checklist(user_id, items)
        
        # Отправляем результат
        await self._send_checklist(message.chat.id, checklist_id, text)
    
    async def _send_checklist(self, chat_id: int, checklist_id: int, original_text: str = ""):
        """Отправка чек-листа пользователю"""
        checklist = self.db.get_checklist(checklist_id)
        
        if not checklist:
            await self.bot.send_message(chat_id, "❌ Чек-лист не найден")
            return
        
        # Формируем текст чек-листа
        text = f"📋 **{checklist['title']}**\n\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[])
        
        for item in checklist['items']:
            checkbox = "✅" if item['is_completed'] else "⬜"
            text += f"{checkbox} {item['text']}\n"
            
            keyboard.inline_keyboard.append([
                InlineKeyboardButton(
                    text=f"{'✅' if item['is_completed'] else '⬜'} {item['text']}",
                    callback_data=f"toggle_{item['id']}"
                )
            ])
        
        # Добавляем информацию о распознавании
        if original_text:
            text += f"\n_Распознано: \"{original_text}\"_"
        
        await self.bot.send_message(chat_id, text, reply_markup=keyboard, parse_mode="Markdown")
    
    async def toggle_item(self, callback: CallbackQuery):
        """Переключение статуса пункта"""
        item_id = int(callback.data.split("_")[1])
        new_status = self.db.toggle_item(item_id)
        
        if new_status is None:
            await callback.answer("❌ Пункт не найден")
            return
        
        # Получаем ID чек-листа для обновления
        # Для простоты перезагружаем весь чек-лист
        await callback.answer(f"{'✅ Выполнено' if new_status else '⬜ Не выполнено'}")
        
        # Находим ID чек-листа (упрощенный подход)
        # В реальном приложении лучше хранить ID чек-листа в callback_data
        await callback.message.delete()
        
        # Отправляем обновленный чек-лист
        # Для этого нужно получить checklist_id из item_id
        # Это можно сделать через базу данных
    
    async def show_checklist(self, callback: CallbackQuery):
        """Показать конкретный чек-лист"""
        checklist_id = int(callback.data.split("_")[1])
        await callback.message.delete()
        await self._send_checklist(callback.message.chat.id, checklist_id)
    
    async def run(self):
        """Запуск бота"""
        logger.info("Бот запускается...")
        await self.dp.start_polling(self.bot)

def main():
    bot = VoiceChecklistBot()
    asyncio.run(bot.run())

if __name__ == "__main__":
    main()
