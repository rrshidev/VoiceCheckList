import asyncio
from bot_simple import VoiceChecklistBot
from database import Database

async def test_checklist_functionality():
    """Тестирование обновленной функциональности чек-листов"""
    print("🧪 Тестирование обновленной логики чек-листов...")
    
    # Инициализация
    db = Database("test_checklist.db")
    
    # Создаем тестовый чек-лист
    user_id = db.add_user(12345, "test_user")
    items = ["Купить молоко", "хлеб", "яйца", "сыр"]
    checklist_id = db.create_checklist(user_id, items, "Тестовый список")
    
    print(f"📋 Создан чек-лист с ID: {checklist_id}")
    
    # Проверяем начальное состояние
    checklist = db.get_checklist(checklist_id)
    print("📄 Начальное состояние:")
    for item in checklist['items']:
        status = "✅" if item['is_completed'] else "⬜"
        print(f"  {status} {item['text']} (ID: {item['id']})")
    
    # Тестируем переключение статуса
    first_item_id = checklist['items'][0]['id']
    print(f"\n🔄 Переключаем статус пункта с ID: {first_item_id}")
    
    new_status = db.toggle_item(first_item_id)
    print(f"Статус изменен на: {'✅' if new_status else '⬜'}")
    
    # Проверяем обновленное состояние
    updated_checklist = db.get_checklist(checklist_id)
    print("\n📄 Обновленное состояние:")
    for item in updated_checklist['items']:
        status = "✅" if item['is_completed'] else "⬜"
        print(f"  {status} {item['text']} (ID: {item['id']})")
    
    # Тестируем формат callback_data
    print("\n📝 Примеры callback_data для кнопок:")
    for item in updated_checklist['items']:
        callback_data = f"toggle_{item['id']}_checklist_{checklist_id}"
        print(f"  {item['text']}: {callback_data}")
    
    print("\n✅ Тест завершен! Теперь кнопки должны работать корректно.")
    print("📱 Попробуйте в Telegram:")
    print("  1. Нажмите на любой пункт в чек-листе")
    print("  2. Сообщение должно обновиться, а не исчезнуть")
    print("  3. Статус пункта должен измениться")

if __name__ == "__main__":
    asyncio.run(test_checklist_functionality())
