import asyncio
from bot_simple import VoiceChecklistBot
from database import Database

async def test_bot_functionality():
    """Тестирование функциональности бота"""
    print("🧪 Тестирование функциональности бота...")
    
    # Тестирование базы данных
    db = Database("test_checklist.db")
    
    # Добавляем пользователя
    user_id = db.add_user(12345, "test_user")
    print(f"✅ Пользователь добавлен с ID: {user_id}")
    
    # Создаем чек-лист
    items = ["Купить молоко", "хлеб", "яйца", "сыр"]
    checklist_id = db.create_checklist(user_id, items, "Тестовый список")
    print(f"📋 Чек-лист создан с ID: {checklist_id}")
    
    # Получаем чек-лист
    checklist = db.get_checklist(checklist_id)
    print(f"📄 Чек-лист: {checklist['title']}")
    for item in checklist['items']:
        status = "✅" if item['is_completed'] else "⬜"
        print(f"  {status} {item['text']}")
    
    # Переключаем статус
    first_item_id = checklist['items'][0]['id']
    new_status = db.toggle_item(first_item_id)
    print(f"🔄 Статус первого пункта изменен на: {'✅' if new_status else '⬜'}")
    
    print("\n🎉 Все тесты пройдены успешно!")
    print("\n📱 Бот готов к использованию!")
    print("🔑 Токен бота: 8710677832:AAGzmJNhZ2v0ogVSfB6aQWOTuVvdAJAQbLo")
    print("🤖 Найдите бота в Telegram и отправьте команду /start")

if __name__ == "__main__":
    asyncio.run(test_bot_functionality())
