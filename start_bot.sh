#!/bin/bash
# Скрипт для запуска Telegram бота

# Перейти в корень проекта (где находится этот скрипт)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🤖 Запуск Telegram бота..."
echo "📁 Рабочая директория: $(pwd)"

# Активировать виртуальное окружение
if [ ! -d "venv" ]; then
    echo "❌ Виртуальное окружение не найдено!"
    echo "Создайте его командой: python3 -m venv venv"
    exit 1
fi

source venv/bin/activate

# Проверить, что мы в правильной директории
if [ ! -f "bot.py" ]; then
    echo "❌ Файл bot.py не найден!"
    echo "Убедитесь, что вы запускаете скрипт из корня проекта"
    exit 1
fi

# Запустить бота
echo "✅ Запуск бота..."
python bot.py

