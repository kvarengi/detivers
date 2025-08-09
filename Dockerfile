# syntax=docker/dockerfile:1
FROM python:3.11-slim AS base

WORKDIR /app

# Устанавливаем зависимости
COPY requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копируем код
COPY . .

# Значение по умолчанию — показать помощь
CMD ["python", "-m", "pip", "list"]
