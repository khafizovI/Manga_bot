#!/bin/bash
# Скрипт для запуска FastAPI backend сервера

# Перейти в корень проекта (где находится этот скрипт)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Запуск FastAPI backend..."
echo "📁 Рабочая директория: $(pwd)"

# Активировать виртуальное окружение
if [ ! -d "venv" ]; then
    echo "❌ Виртуальное окружение не найдено!"
    echo "Создайте его командой: python3 -m venv venv"
    exit 1
fi

source venv/bin/activate

# Проверить, что мы в правильной директории
if [ ! -f "backend/main.py" ]; then
    echo "❌ Файл backend/main.py не найден!"
    echo "Убедитесь, что вы запускаете скрипт из корня проекта"
    exit 1
fi

# Запустить uvicorn
echo "✅ Запуск uvicorn..."
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

