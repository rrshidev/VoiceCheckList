import os
import asyncio
from bot_simple import VoiceChecklistBot
from database import Database

async def debug_voice_processing():
    """Отладка обработки голосовых сообщений"""
    print("🔍 Отладка обработки голосовых сообщений...")
    
    # Проверяем наличие FFmpeg
    import subprocess
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        print("✅ FFmpeg найден:")
        print(result.stdout.split('\n')[0])  # Первая строка с версией
    except FileNotFoundError:
        print("❌ FFmpeg НЕ найден в системе!")
        print("📝 Это причина проблемы с распознаванием голоса")
        print("🔧 Нужно установить FFmpeg:")
        print("   1. Скачайте с https://ffmpeg.org/download.html")
        print("   2. Распакуйте в C:\\ffmpeg")
        print("   3. Добавьте C:\\ffmpeg\\bin в PATH")
        return
    
    # Проверяем модель Vosk
    model_path = "models/vosk-model-small-ru-0.22"
    if os.path.exists(model_path):
        print(f"✅ Модель Vosk найдена: {model_path}")
        
        # Проверяем содержимое папки модели
        files = os.listdir(model_path)
        print(f"📁 Файлы в модели: {len(files)} файлов")
        
        # Проверяем ключевые файлы
        key_files = ['am/final.mdl', 'graph/HCLr.fst', 'graph/Gr.fst', 'ivector/final.ie']
        for file in key_files:
            file_path = os.path.join(model_path, file)
            if os.path.exists(file_path):
                print(f"  ✅ {file}")
            else:
                print(f"  ❌ {file} - НЕ НАЙДЕН")
    else:
        print(f"❌ Модель Vosk НЕ найдена: {model_path}")
        print("🔧 Запустите: python download_model.py")
        return
    
    # Тестируем STT
    try:
        from stt import SpeechToText
        stt = SpeechToText(model_path)
        print("✅ STT модуль загружен успешно")
        
        # Пробуем распознать тишину (тест)
        print("🧪 Тест распознавания...")
        # Создаем тестовый файл
        test_audio = "test_silence.wav"
        
        # Создаем WAV файл с тишиной
        import wave
        import struct
        with wave.open(test_audio, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            silence = struct.pack('<h', 0) * 16000  # 1 секунда тишины
            wf.writeframes(silence)
        
        # Пробуем распознать
        result = stt.recognize_audio(test_audio)
        print(f"📝 Результат распознавания: '{result}'")
        
        # Удаляем тестовый файл
        if os.path.exists(test_audio):
            os.remove(test_audio)
            
    except Exception as e:
        print(f"❌ Ошибка STT: {e}")
        return
    
    print("\n🎉 Отладка завершена!")
    print("📱 Если все проверки пройдены, проблема в:")
    print("   1. Формате аудио от Telegram")
    print("   2. Правах доступа к файлам")
    print("   3. Временных файлах")

if __name__ == "__main__":
    asyncio.run(debug_voice_processing())
