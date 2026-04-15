FROM python:3.14-slim

WORKDIR /app

# Установка зависимостей
COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY src/ /app/
COPY materials/ /app/materials/

# Создание пользователя для запуска
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["gunicorn", "robinson_cruise.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]