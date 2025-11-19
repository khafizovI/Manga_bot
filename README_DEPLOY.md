# 🚀 Инструкция по запуску и деплою Manga Bot

## 📋 Структура проекта

- **Backend (FastAPI)**: `backend/` - REST API сервер
- **Bot (Aiogram)**: `bot.py` или `bot/bot.py` - Telegram бот
- **Frontend**: `webapp/` - веб-интерфейс (Telegram Mini App)
- **Database**: PostgreSQL
- **Storage**: S3-совместимое хранилище (Cloudflare R2)

## 🔧 Установка и настройка

### 1. Установка зависимостей

```bash
# Активировать виртуальное окружение
source venv/bin/activate

# Или создать новое
python -m venv venv
source venv/bin/activate

# Установить зависимости
pip install -r requirements.txt
```

### 2. Настройка .env файла

Создайте файл `.env` в корне проекта:

```env
# Bot
BOT_TOKEN=your_telegram_bot_token
BOT_USERNAME=@your_bot_username

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=manga_bot
DB_USER=postgres
DB_PASSWORD=your_password

# S3 Storage (Cloudflare R2 или другой S3-совместимый)
S3_BUCKET=your_bucket_name
S3_ACCESS_KEY=your_access_key
S3_SECRET_KEY=your_secret_key
S3_ENDPOINT=https://your_endpoint.com
S3_REGION=auto

# Payment
PAYMENT_CARD_NUMBER=8600 1234 5678 9012
PAYMENT_CARD_OWNER=YOUR NAME
PAYMENT_CARD_NUMBER_2=8600 9876 5432 1098
PAYMENT_CARD_OWNER_2=ANOTHER NAME

# Mini App URL
MINI_APP_URL=https://your-frontend-url.com
# Backend media proxy URL (используется в ответах API)
MEDIA_BASE_URL=http://localhost:8000/media
```

### 3. Настройка базы данных

```bash
# Убедитесь, что PostgreSQL запущен
sudo systemctl start postgresql

# Создайте базу данных
createdb manga_bot

# Инициализируйте таблицы
python init_db.py
```

## 🚀 Запуск проекта

### Вариант 1: Использование скриптов (рекомендуется)

```bash
# Сделать скрипты исполняемыми
chmod +x start_backend.sh start_bot.sh start_all.sh

# Запустить только backend
./start_backend.sh

# Запустить только бота (в другом терминале)
./start_bot.sh

# Или запустить всё вместе
./start_all.sh
```

### Вариант 2: Ручной запуск

**Терминал 1 - Backend:**
```bash
source venv/bin/activate
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Терминал 2 - Bot:**
```bash
source venv/bin/activate
python bot.py
```

### Проверка работы

- Backend: http://localhost:8000/health
- API Docs: http://localhost:8000/docs
- Bot: напишите `/start` боту в Telegram

## 📁 Точки входа

### Backend (FastAPI)
- **Файл**: `backend/main.py`
- **Команда**: `uvicorn backend.main:app --host 0.0.0.0 --port 8000`
- **Порт**: 8000

### Bot (Aiogram)
- **Файл**: `bot.py` (основной, использует handlers из `handlers/`)
- **Альтернатива**: `bot/bot.py` (использует handlers из `bot/handlers/`)
- **Команда**: `python bot.py` или `python -m bot.bot`

### Frontend
- **Папка**: `webapp/`
- **Локальный запуск**: `cd webapp && npx http-server . -p 3000`
- **Деплой**: загрузить на Netlify/Vercel или другой хостинг

## 🐳 Деплой в продакшн

### Вариант 1: Systemd (Linux)

Создайте файлы сервисов:

**`/etc/systemd/system/manga-backend.service`:**
```ini
[Unit]
Description=Manga Bot Backend
After=network.target postgresql.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/Manga_bot (2)
Environment="PATH=/path/to/Manga_bot (2)/venv/bin"
ExecStart=/path/to/Manga_bot (2)/venv/bin/uvicorn backend.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**`/etc/systemd/system/manga-bot.service`:**
```ini
[Unit]
Description=Manga Bot Telegram
After=network.target postgresql.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/Manga_bot (2)
Environment="PATH=/path/to/Manga_bot (2)/venv/bin"
ExecStart=/path/to/Manga_bot (2)/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Запуск:
```bash
sudo systemctl enable manga-backend manga-bot
sudo systemctl start manga-backend manga-bot
```

### Вариант 2: Docker (рекомендуется)

Создайте `Dockerfile` и `docker-compose.yml` (см. ниже)

### Импорт готовых манг из Cloudflare R2

1. Заполните `.env` значениями `S3_*`
2. Активируйте виртуальное окружение:
   ```bash
   source venv/bin/activate
   ```
3. Запустите скрипт импорта:
   ```bash
   python import_cloud_manga.py
   ```
   Он просканирует бакет `manga/…`, создаст записи в PostgreSQL, а все обложки и страницы будут доступны через `http://<backend>/media/...`.

## ⚠️ Важные замечания

1. **Безопасность**: 
   - Измените `allow_origins=["*"]` в `backend/main.py` на конкретные домены
   - Убедитесь, что все секреты в `.env`, а не в коде

2. **База данных**: 
   - Регулярно делайте бэкапы PostgreSQL
   - Настройте автоматические бэкапы

3. **Мониторинг**: 
   - Настройте логирование
   - Используйте PM2, supervisor или systemd для автозапуска

4. **Frontend**: 
   - Обновите URL API в `webapp/js/*.js` на продакшн URL
   - Настройте CORS на backend

## 🔍 Решение проблем

### Ошибка подключения к БД
- Проверьте, что PostgreSQL запущен: `sudo systemctl status postgresql`
- Проверьте credentials в `.env`
- Проверьте, что база создана: `psql -l | grep manga_bot`

### Ошибки при запуске uvicorn
- Убедитесь, что все зависимости установлены: `pip install -r requirements.txt`
- Проверьте, что порт 8000 свободен: `lsof -i :8000`
- Проверьте логи: `tail -f backend.log`

### Бот не отвечает
- Проверьте BOT_TOKEN в `.env`
- Убедитесь, что backend запущен (бот использует API)
- Проверьте логи: `tail -f bot.log`

