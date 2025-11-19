#!/bin/bash
# Скрипт для исправления пароля PostgreSQL

echo "🔧 Исправление пароля PostgreSQL"
echo ""
echo "Выбери вариант:"
echo "1. Установить пароль 'postgres' для пользователя postgres"
echo "2. Установить пароль '1234' для пользователя postgres (старый пароль)"
echo "3. Ввести свой пароль"
echo ""
read -p "Выбери вариант (1/2/3): " choice

case $choice in
    1)
        PASSWORD="postgres"
        ;;
    2)
        PASSWORD="1234"
        ;;
    3)
        read -sp "Введи новый пароль: " PASSWORD
        echo ""
        ;;
    *)
        echo "❌ Неверный выбор"
        exit 1
        ;;
esac

echo "🔑 Установка пароля '$PASSWORD' для пользователя postgres..."

# Установить пароль в PostgreSQL
sudo -u postgres psql -c "ALTER USER postgres PASSWORD '$PASSWORD';" 2>&1

if [ $? -eq 0 ]; then
    echo "✅ Пароль установлен в PostgreSQL"
    
    # Обновить .env файл
    if [ -f .env ]; then
        # Проверить, есть ли уже DB_PASSWORD в .env
        if grep -q "^DB_PASSWORD=" .env; then
            # Заменить существующий пароль
            sed -i "s/^DB_PASSWORD=.*/DB_PASSWORD=$PASSWORD/" .env
            echo "✅ Пароль обновлен в .env файле"
        else
            # Добавить пароль, если его нет
            echo "DB_PASSWORD=$PASSWORD" >> .env
            echo "✅ Пароль добавлен в .env файл"
        fi
    else
        echo "⚠️  .env файл не найден, создай его вручную"
    fi
    
    echo ""
    echo "✅ Готово! Теперь можно запустить:"
    echo "   python init_db.py  # Инициализировать таблицы"
    echo "   ./start_backend.sh  # Запустить backend"
else
    echo "❌ Ошибка установки пароля"
    exit 1
fi

