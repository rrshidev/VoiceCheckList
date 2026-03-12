import os
import tempfile
import wave
import struct
from stt import SpeechToText

def create_test_voice():
    """Создает тестовый WAV файл с простым аудио"""
    test_file = "test_voice.wav"
    
    try:
        # Создаем WAV файл с синусоидой (тестовый сигнал)
        sample_rate = 16000
        duration = 2  # 2 секунды
        frequency = 440  # 440 Гц (нота Ля)
        
        with wave.open(test_file, 'wb') as wf:
            wf.setnchannels(1)  # Моно
            wf.setsampwidth(2)  # 16 бит
            wf.setframerate(sample_rate)
            
            # Генерируем синусоиду
            n_samples = sample_rate * duration
            for i in range(n_samples):
                # Генерируем простой тестовый сигнал
                t = i / sample_rate
                value = int(16000 * (i % 1000) / 1000)  # Простой пилообразный сигнал
                # Ограничиваем значения
                value = max(-32768, min(32767, value))
                wf.writeframes(struct.pack('<h', value))
        
        print(f"✅ Тестовый файл создан: {test_file}")
        return test_file
        
    except Exception as e:
        print(f"❌ Ошибка создания тестового файла: {e}")
        return None

def test_voice_recognition():
    """Тестирование распознавания голоса"""
    print("🎤 Тестирование распознавания голосовых сообщений...")
    
    # Создаем тестовый файл
    test_file = create_test_voice()
    if not test_file:
        return
    
    try:
        # Инициализируем STT
        stt = SpeechToText("models/vosk-model-small-ru-0.22")
        print("✅ STT инициализирован")
        
        # Распознаем тестовый файл
        print("🔍 Распознавание тестового файла...")
        result = stt.recognize_audio(test_file)
        print(f"📝 Результат: '{result}'")
        
        # Тестируем парсинг
        if result:
            items = stt.parse_checklist_items(result)
            print(f"📋 Пункты чек-листа: {items}")
        
    except Exception as e:
        print(f"❌ Ошибка распознавания: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Удаляем тестовый файл
        if os.path.exists(test_file):
            os.remove(test_file)
            print("🗑️ Тестовый файл удален")

def test_ffmpeg_conversion():
    """Тестирование конвертации FFmpeg"""
    print("🔄 Тестирование FFmpeg...")
    
    # Создаем тестовый OGG файл (пустой для теста)
    test_ogg = "test.ogg"
    test_wav = "test.wav"
    
    try:
        # Создаем пустой файл
        with open(test_ogg, 'wb') as f:
            f.write(b'\x00' * 1000)  # Пустой файл
        
        # Пробуем конвертировать
        import subprocess
        cmd = [
            'ffmpeg', '-i', test_ogg,
            '-ar', '16000',  # Частота дискретизации
            '-ac', '1',      # Моно
            '-y',            # Перезаписать
            test_wav
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ FFmpeg конвертация работает")
        else:
            print(f"❌ Ошибка FFmpeg: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Ошибка теста FFmpeg: {e}")
    
    finally:
        # Удаляем тестовые файлы
        for f in [test_ogg, test_wav]:
            if os.path.exists(f):
                os.remove(f)

if __name__ == "__main__":
    print("🧪 Полное тестирование голосовых сообщений...")
    print("=" * 50)
    
    test_ffmpeg_conversion()
    print()
    test_voice_recognition()
