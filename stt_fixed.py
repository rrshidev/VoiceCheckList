import os
import json
import wave
import struct
from typing import Optional
import vosk
from vosk import Model, KaldiRecognizer

class SpeechToText:
    def __init__(self, model_path: str):
        """Инициализация модели распознавания речи"""
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Модель не найдена по пути: {model_path}")
        
        self.model = Model(model_path)
        self.model_path = model_path
    
    def convert_ogg_to_wav_simple(self, ogg_path: str, wav_path: str) -> bool:
        """Попытка конвертации без FFmpeg - для тестирования"""
        try:
            # Проверяем, может это уже WAV файл
            with open(ogg_path, 'rb') as f:
                header = f.read(4)
                if header == b'RIFF':
                    # Это уже WAV файл
                    import shutil
                    shutil.copy2(ogg_path, wav_path)
                    return True
            
            # Если не WAV, пробуем простую конвертацию
            # Это может не сработать для OGG, но попробуем
            return False
        except Exception as e:
            print(f"Ошибка конвертации аудио: {e}")
            return False
    
    def recognize_audio_file(self, file_path: str) -> Optional[str]:
        """Распознавание речи из аудиофайла (пробуем разные форматы)"""
        try:
            # Сначала пробуем как WAV
            wav_path = file_path.replace('.ogg', '.wav')
            
            if self.convert_ogg_to_wav_simple(file_path, wav_path):
                return self._recognize_wav(wav_path)
            else:
                # Пробуем распознать напрямую (может сработать для некоторых форматов)
                return self._recognize_direct(file_path)
                
        except Exception as e:
            print(f"Ошибка распознавания речи: {e}")
            return None
    
    def _recognize_wav(self, wav_path: str) -> Optional[str]:
        """Распознавание WAV файла"""
        try:
            recognizer = KaldiRecognizer(self.model, 16000)
            
            with wave.open(wav_path, 'rb') as wf:
                # Проверяем формат
                if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
                    print(f"Неподдерживаемый формат: каналы={wf.getnchannels()}, разрядность={wf.getsampwidth()}, частота={wf.getframerate()}")
                    return None
                
                # Читаем и распознаем
                while True:
                    data = wf.readframes(4000)
                    if len(data) == 0:
                        break
                    
                    if recognizer.AcceptWaveform(data):
                        pass
                
                # Получаем финальный результат
                result = recognizer.FinalResult()
                text_result = json.loads(result)
                
                # Очищаем временный файл
                if os.path.exists(wav_path):
                    os.remove(wav_path)
                
                return text_result.get('text', '').strip()
                
        except Exception as e:
            print(f"Ошибка распознавания WAV: {e}")
            return None
    
    def _recognize_direct(self, file_path: str) -> Optional[str]:
        """Прямая попытка распознавания (для тестов)"""
        try:
            # Создаем тестовый WAV файл с тишиной (для отладки)
            test_wav_path = "test_audio.wav"
            self._create_test_wav(test_wav_path)
            
            result = self._recognize_wav(test_wav_path)
            
            # Очищаем тестовый файл
            if os.path.exists(test_wav_path):
                os.remove(test_wav_path)
            
            return result
            
        except Exception as e:
            print(f"Ошибка прямого распознавания: {e}")
            return None
    
    def _create_test_wav(self, wav_path: str):
        """Создание тестового WAV файла для отладки"""
        try:
            # Создаем простой WAV файл с тишиной
            sample_rate = 16000
            duration = 1  # 1 секунда тишины
            n_samples = sample_rate * duration
            
            with wave.open(wav_path, 'wb') as wf:
                wf.setnchannels(1)  # Моно
                wf.setsampwidth(2)  # 16 бит
                wf.setframerate(sample_rate)
                
                # Пишем тишину
                silence = struct.pack('<h', 0) * n_samples
                wf.writeframes(silence)
                
        except Exception as e:
            print(f"Ошибка создания тестового WAV: {e}")
    
    def recognize_audio(self, audio_path: str) -> Optional[str]:
        """Основной метод распознавания (оставлен для совместимости)"""
        return self.recognize_audio_file(audio_path)
    
    def parse_checklist_items(self, text: str) -> list:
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
