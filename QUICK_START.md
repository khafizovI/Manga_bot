# 🚀 Быстрый старт - Manga Bot

## ⚡ Быстрая установка (5 минут)

### 1. Подготовка окружения

```bash
# Перейти в папку проекта
cd "/home/zxsad1212/startup/Manga_bot (2)"

# Активировать виртуальное окружение
source venv/bin/activate

# Или создать новое, если его нет
python -m venv venv
source venv/bin/activate
```

### 2. Установка зависимостей

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Настройка .env

```bash
# Скопировать пример
cp .env.example .env

# Отредактировать .env файл
nano .env  # или используйте любой редактор
```

**Обязательно заполните:**
- `BOT_TOKEN` - токен бота от @BotFather
- `DB_PASSWORD` - пароль PostgreSQL
- `S3_*` - данные для облачного хранилища (если используете)

### 4. Настройка базы данных

```bash
# Убедитесь, что PostgreSQL запущен
sudo systemctl start postgresql

# Создайте базу данных
createdb manga_bot

# Инициализируйте таблицы
python init_db.py
```

### 5. Запуск проекта

**Вариант А: Использование скриптов (рекомендуется)**

```bash
# Терминал 1 - Backend
./start_backend.sh

# Терминал 2 - Bot
./start_bot.sh
```

**Вариант Б: Ручной запуск**

```bash
# Терминал 1 - Backend
source venv/bin/activate
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Терминал 2 - Bot
source venv/bin/activate
python bot.py
```

### 6. Проверка работы

- ✅ Backend: откройте http://localhost:8000/health
- ✅ API Docs: http://localhost:8000/docs
- ✅ Bot: напишите `/start` боту в Telegram

---

## 🐳 Запуск через Docker

```bash
# Создать .env файл (см. выше)
cp .env.example .env
nano .env

# Запустить всё через Docker Compose
docker-compose up -d

# Посмотреть логи
docker-compose logs -f

# Остановить
docker-compose down
```

---

## ⚠️ Частые проблемы

### Ошибка подключения к БД
```bash
# Проверить, что PostgreSQL запущен
sudo systemctl status postgresql

# Проверить credentials в .env
# Убедиться, что база создана
psql -l | grep manga_bot
```

### Ошибки при запуске uvicorn
```bash
# Проверить, что все зависимости установлены
pip install -r requirements.txt

# Проверить, что порт свободен
lsof -i :8000

# Запустить с подробными логами
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --log-level debug
```

### Бот не отвечает
- Проверьте `BOT_TOKEN` в `.env`
- Убедитесь, что backend запущен (бот использует API)
- Проверьте логи бота

---

## 📝 Структура проекта

- `backend/` - FastAPI сервер (REST API)
- `bot.py` - Telegram бот (Aiogram)
- `webapp/` - Frontend (Telegram Mini App)
- `config.py` - Конфигурация
- `.env` - Секреты и настройки (не коммитить!)

---

## 🔗 Полезные ссылки

- FastAPI Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- Полная документация: `README_DEPLOY.md`

