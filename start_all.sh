#!/bin/bash
# Скрипт для запуска всего проекта (backend + bot в фоне)

echo "🚀 Запуск всего проекта..."
cd "$(dirname "$0")"
source venv/bin/activate

# Запуск backend в фоне
echo "Запуск FastAPI backend..."
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend запущен (PID: $BACKEND_PID)"

# Ждем немного, чтобы backend успел запуститься
sleep 3

# Запуск бота
echo "Запуск Telegram бота..."
python bot.py > bot.log 2>&1 &
BOT_PID=$!
echo "Bot запущен (PID: $BOT_PID)"

echo ""
echo "✅ Проект запущен!"
echo "Backend: http://localhost:8000"
echo "Логи backend: tail -f backend.log"
echo "Логи bot: tail -f bot.log"
echo ""
echo "Для остановки: kill $BACKEND_PID $BOT_PID"

# Ждем завершения
wait

