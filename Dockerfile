FROM python:3.11-slim

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    ffmpeg \
    wget \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем requirements и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код бота
COPY bot_simple.py stt.py database.py download_model.py ./

# Создаем папку для моделей
RUN mkdir -p models

# Скачиваем модель Vosk
RUN python download_model.py

# Копируем .env.example если .env не существует
COPY .env.example .env

# Создаем папку для данных
RUN mkdir -p data

# Команда запуска
CMD ["python", "bot_simple.py"]
