#!/bin/bash
# Скрипт для установки и настройки PostgreSQL

echo "🔧 Установка PostgreSQL..."

# Проверить, установлен ли PostgreSQL
if command -v psql &> /dev/null; then
    echo "✅ PostgreSQL уже установлен"
else
    echo "📦 Установка PostgreSQL..."
    sudo apt-get update
    sudo apt-get install -y postgresql postgresql-contrib
fi

# Запустить PostgreSQL
echo "🚀 Запуск PostgreSQL..."
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Проверить статус
if sudo systemctl is-active --quiet postgresql; then
    echo "✅ PostgreSQL запущен"
else
    echo "❌ Ошибка запуска PostgreSQL"
    exit 1
fi

# Создать базу данных
echo "📊 Создание базы данных..."
sudo -u postgres psql -c "CREATE DATABASE manga_bot;" 2>/dev/null || echo "База данных уже существует"

# Установить пароль для пользователя postgres (если нужно)
echo ""
echo "⚠️  ВАЖНО: Нужно установить пароль для пользователя postgres"
echo "Выполни вручную:"
echo "  sudo -u postgres psql"
echo "  ALTER USER postgres PASSWORD 'твой_пароль';"
echo "  \\q"
echo ""
echo "Или используй команду:"
echo "  sudo -u postgres psql -c \"ALTER USER postgres PASSWORD 'твой_пароль';\""
echo ""
echo "✅ После установки пароля обнови файл .env:"
echo "  DB_PASSWORD=твой_пароль"

