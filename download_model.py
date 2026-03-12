import os
import urllib.request
import zipfile
from pathlib import Path

def download_vosk_model():
    """Скачивание модели Vosk для русского языка"""
    model_url = "https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip"
    model_dir = "models"
    model_name = "vosk-model-small-ru-0.22"
    
    # Создаем папку для моделей
    Path(model_dir).mkdir(exist_ok=True)
    
    model_path = os.path.join(model_dir, model_name)
    
    if os.path.exists(model_path):
        print(f"Модель уже существует в {model_path}")
        return model_path
    
    zip_path = os.path.join(model_dir, f"{model_name}.zip")
    
    print(f"Скачиваю модель из {model_url}...")
    try:
        urllib.request.urlretrieve(model_url, zip_path)
        print("Модель скачана, распаковываю...")
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(model_dir)
        
        # Удаляем zip файл
        os.remove(zip_path)
        
        print(f"Модель успешно установлена в {model_path}")
        return model_path
        
    except Exception as e:
        print(f"Ошибка при скачивании модели: {e}")
        return None

if __name__ == "__main__":
    download_vosk_model()
