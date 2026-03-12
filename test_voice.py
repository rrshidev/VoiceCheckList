import asyncio
from stt import SpeechToText

async def test_voice_recognition():
    """Тестирование распознавания речи"""
    print("🎤 Тестирование распознавания речи...")
    
    try:
        # Инициализация STT
        stt = SpeechToText("models/vosk-model-small-ru-0.22")
        print("✅ Модель Vosk загружена успешно")
        
        # Тест парсинга текста
        test_text = "купить молоко хлеб яйца и сыр"
        items = stt.parse_checklist_items(test_text)
        
        print(f"📝 Тестовый текст: '{test_text}'")
        print(f"📋 Распознанные пункты: {items}")
        
        # Тест с различными разделителями
        test_cases = [
            "купить молоко, хлеб, яйца и сыр",
            "молоко хлеб яйца сыр",
            "нужно купить молоко а также хлеб и ещё яйца",
        ]
        
        print("\n🧪 Тестирование парсинга различных фраз:")
        for i, text in enumerate(test_cases, 1):
            items = stt.parse_checklist_items(text)
            print(f"{i}. '{text}' → {items}")
        
        print("\n🎉 Голосовое распознавание готово к тестированию!")
        print("📱 Теперь можно отправлять голосовые сообщения в Telegram")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("🔧 Убедитесь что:")
        print("  1. Модель Vosk скачана: python download_model.py")
        print("  2. FFmpeg установлен в системе")

if __name__ == "__main__":
    asyncio.run(test_voice_recognition())
