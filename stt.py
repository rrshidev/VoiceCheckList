import os
import json
import wave
import subprocess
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
    
    def convert_ogg_to_wav(self, ogg_path: str, wav_path: str) -> bool:
        """Конвертация OGG в WAV с помощью FFmpeg"""
        try:
            cmd = [
                'ffmpeg', '-i', ogg_path,
                '-ar', '16000',  # Частота дискретизации для Vosk
                '-ac', '1',      # Моно
                '-y',            # Перезаписать если существует
                wav_path
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Ошибка конвертации аудио: {e}")
            return False
    
    def recognize_audio(self, audio_path: str) -> Optional[str]:
        """Распознавание речи из аудиофайла"""
        wav_path = None
        try:
            # Конвертируем в нужный формат
            wav_path = audio_path.replace('.ogg', '.wav')
            if not self.convert_ogg_to_wav(audio_path, wav_path):
                return None
            
            # Распознаем речь
            recognizer = KaldiRecognizer(self.model, 16000)
            
            with wave.open(wav_path, 'rb') as wf:
                # Проверяем формат
                if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
                    raise ValueError("Аудиофайл должен быть в формате: моно, 16 бит, 16 кГц")
                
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
                
                return text_result.get('text', '').strip()
                
        except Exception as e:
            print(f"Ошибка распознавания речи: {e}")
            return None
        finally:
            # Очищаем временный файл в любом случае
            if wav_path and os.path.exists(wav_path):
                try:
                    os.remove(wav_path)
                except Exception as e:
                    print(f"Ошибка удаления временного файла: {e}")
    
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
