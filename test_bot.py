import os
import sqlite3
from typing import List, Dict, Optional
from datetime import datetime

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Инициализация базы данных"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Таблица пользователей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    telegram_id INTEGER UNIQUE,
                    username TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица чек-листов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS checklists (
                    id INTEGER PRIMARY KEY,
                    user_id INTEGER,
                    title TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Таблица пунктов чек-листа
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS checklist_items (
                    id INTEGER PRIMARY KEY,
                    checklist_id INTEGER,
                    text TEXT,
                    is_completed BOOLEAN DEFAULT FALSE,
                    order_index INTEGER,
                    FOREIGN KEY (checklist_id) REFERENCES checklists (id)
                )
            ''')
            
            conn.commit()
    
    def add_user(self, telegram_id: int, username: str = None) -> int:
        """Добавление нового пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO users (telegram_id, username)
                VALUES (?, ?)
            ''', (telegram_id, username))
            conn.commit()
            
            # Получаем ID пользователя
            cursor.execute('SELECT id FROM users WHERE telegram_id = ?', (telegram_id,))
            return cursor.fetchone()[0]
    
    def create_checklist(self, user_id: int, items: List[str], title: str = None) -> int:
        """Создание нового чек-листа"""
        if not title:
            title = f"Чек-лист от {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Создаем чек-лист
            cursor.execute('''
                INSERT INTO checklists (user_id, title)
                VALUES (?, ?)
            ''', (user_id, title))
            checklist_id = cursor.lastrowid
            
            # Добавляем пункты
            for i, item in enumerate(items):
                if item.strip():  # Пропускаем пустые пункты
                    cursor.execute('''
                        INSERT INTO checklist_items (checklist_id, text, order_index)
                        VALUES (?, ?, ?)
                    ''', (checklist_id, item.strip(), i))
            
            conn.commit()
            return checklist_id
    
    def get_checklist(self, checklist_id: int) -> Optional[Dict]:
        """Получение чек-листа по ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Получаем информацию о чек-листе
            cursor.execute('''
                SELECT id, title, created_at FROM checklists
                WHERE id = ?
            ''', (checklist_id,))
            checklist_info = cursor.fetchone()
            
            if not checklist_info:
                return None
            
            # Получаем пункты
            cursor.execute('''
                SELECT id, text, is_completed, order_index
                FROM checklist_items
                WHERE checklist_id = ?
                ORDER BY order_index
            ''', (checklist_id,))
            items = cursor.fetchall()
            
            return {
                'id': checklist_info[0],
                'title': checklist_info[1],
                'created_at': checklist_info[2],
                'items': [
                    {
                        'id': item[0],
                        'text': item[1],
                        'is_completed': bool(item[2]),
                        'order_index': item[3]
                    }
                    for item in items
                ]
            }
    
    def toggle_item(self, item_id: int) -> bool:
        """Переключение статуса пункта"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Получаем текущий статус
            cursor.execute('SELECT is_completed FROM checklist_items WHERE id = ?', (item_id,))
            result = cursor.fetchone()
            
            if not result:
                return False
            
            new_status = not result[0]
            
            # Обновляем статус
            cursor.execute('''
                UPDATE checklist_items
                SET is_completed = ?
                WHERE id = ?
            ''', (new_status, item_id))
            
            conn.commit()
            return new_status
    
    def get_user_checklists(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Получение чек-листов пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, title, created_at
                FROM checklists
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (user_id, limit))
            
            checklists = []
            for row in cursor.fetchall():
                checklists.append({
                    'id': row[0],
                    'title': row[1],
                    'created_at': row[2]
                })
            
            return checklists

def parse_checklist_items(text: str) -> list:
    """Парсинг текста для извлечения пунктов чек-листа"""
    if not text:
        return []
    
    # Разделяем текст по различным разделителям
    separators = [',', ';', '\n', ' и ', ' а также ', ' плюс ', ' ещё ']
    items = [text]
    
    for sep in separators:
        new_items = []
        for item in items:
            new_items.extend(item.split(sep))
        items = new_items
    
    # Очищаем и фильтруем пункты
    cleaned_items = []
    for item in items:
        cleaned = item.strip()
        # Удаляем артикли и союзы в начале
        if cleaned.lower().startswith(('и ', 'а ', 'но ', 'да ')):
            cleaned = cleaned[2:].strip()
        
        # Добавляем если не пустой и не слишком короткий
        if len(cleaned) > 1:
            cleaned_items.append(cleaned)
    
    return cleaned_items

def format_checklist(checklist: Dict) -> str:
    """Форматирование чек-листа для вывода"""
    text = f"📋 **{checklist['title']}**\n\n"
    
    for item in checklist['items']:
        checkbox = "✅" if item['is_completed'] else "⬜"
        text += f"{checkbox} {item['text']}\n"
    
    return text

# Тестирование функциональности
def test_bot():
    print("🧪 Тестирование бота...")
    
    # Инициализация базы данных
    db = Database("test_checklist.db")
    
    # Добавляем тестового пользователя
    user_id = db.add_user(12345, "test_user")
    print(f"✅ Пользователь добавлен с ID: {user_id}")
    
    # Тестируем парсинг текста
    test_text = "Купить молоко, хлеб, яйца и сыр"
    items = parse_checklist_items(test_text)
    print(f"📝 Распознанные пункты: {items}")
    
    # Создаем чек-лист
    checklist_id = db.create_checklist(user_id, items, "Тестовый список")
    print(f"📋 Чек-лист создан с ID: {checklist_id}")
    
    # Получаем и выводим чек-лист
    checklist = db.get_checklist(checklist_id)
    formatted = format_checklist(checklist)
    print(f"\n{formatted}")
    
    # Тестируем переключение статуса
    first_item_id = checklist['items'][0]['id']
    new_status = db.toggle_item(first_item_id)
    print(f"\n🔄 Статус первого пункта изменен на: {'✅' if new_status else '⬜'}")
    
    # Выводим обновленный чек-лист
    updated_checklist = db.get_checklist(checklist_id)
    updated_formatted = format_checklist(updated_checklist)
    print(f"\n{updated_formatted}")
    
    print("\n🎉 Все тесты пройдены успешно!")

if __name__ == "__main__":
    test_bot()
