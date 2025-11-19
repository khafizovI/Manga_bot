#!/bin/bash
# Скрипт для запуска Frontend (веб-интерфейс)

# Перейти в корень проекта
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/webapp"

echo "🌐 Запуск Frontend..."
echo "📁 Рабочая директория: $(pwd)"

# Проверить, что мы в правильной директории
if [ ! -f "index.html" ]; then
    echo "❌ Файл index.html не найден!"
    echo "Убедитесь, что вы запускаете скрипт из корня проекта"
    exit 1
fi

# Установить зависимости, если нужно
if [ ! -d "node_modules" ]; then
    echo "📦 Установка зависимостей..."
    npm install
fi

# Запустить HTTP сервер
echo "✅ Запуск HTTP сервера на http://localhost:3000"
echo ""
echo "🌐 Frontend будет доступен по адресу:"
echo "   http://localhost:3000"
echo ""
echo "⚠️  Убедитесь, что backend запущен на http://localhost:8000"
echo ""

npm start

