# 🔧 Исправление ошибки подключения к PostgreSQL

## ❌ Ошибка: `ConnectionRefusedError: [Errno 111] Connection refused`

Это означает, что PostgreSQL либо не запущен, либо недоступен.

## 🔍 Диагностика

### 1. Проверить, установлен ли PostgreSQL

```bash
which psql
# или
psql --version
```

Если команда не найдена, PostgreSQL не установлен.

### 2. Проверить, запущен ли PostgreSQL

```bash
# Способ 1
sudo systemctl status postgresql

# Способ 2
sudo service postgresql status

# Способ 3
pg_isready -h localhost -p 5432
```

### 3. Проверить, слушается ли порт 5432

```bash
netstat -tuln | grep 5432
# или
ss -tuln | grep 5432
```

## ✅ Решение

### Вариант 1: Установить и запустить PostgreSQL

**Ubuntu/Debian:**
```bash
# Установить PostgreSQL
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# Запустить PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql  # Автозапуск при загрузке

# Проверить статус
sudo systemctl status postgresql
```

**Создать базу данных:**
```bash
# Переключиться на пользователя postgres
sudo -u postgres psql

# В psql выполнить:
CREATE DATABASE manga_bot;
CREATE USER postgres WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE manga_bot TO postgres;
\q
```

**Или через команду:**
```bash
sudo -u postgres createdb manga_bot
```

### Вариант 2: Использовать Docker для PostgreSQL

Если не хочешь устанавливать PostgreSQL на систему:

```bash
# Запустить PostgreSQL в Docker
docker run --name manga_postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=manga_bot \
  -p 5432:5432 \
  -d postgres:15

# Проверить
docker ps | grep postgres
```

### Вариант 3: Использовать удаленный PostgreSQL

Если у тебя есть удаленный PostgreSQL сервер, обнови `.env`:

```env
DB_HOST=your_remote_host
DB_PORT=5432
DB_NAME=manga_bot
DB_USER=your_user
DB_PASSWORD=your_password
```

## 🔧 После установки PostgreSQL

1. **Обновить .env файл** с правильными credentials:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=manga_bot
DB_USER=postgres
DB_PASSWORD=твой_пароль
```

2. **Инициализировать таблицы:**
```bash
cd "/home/zxsad1212/startup/Manga_bot (2)"
source venv/bin/activate
python init_db.py
```

3. **Запустить backend:**
```bash
./start_backend.sh
```

## 🧪 Проверка подключения

```bash
# Проверить подключение через Python
source venv/bin/activate
python3 -c "
import asyncio
import asyncpg

async def test():
    try:
        conn = await asyncpg.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password='твой_пароль',
            database='manga_bot'
        )
        print('✅ Подключение успешно!')
        await conn.close()
    except Exception as e:
        print(f'❌ Ошибка: {e}')

asyncio.run(test())
"
```

## ⚠️ Частые проблемы

1. **PostgreSQL не запущен:**
   ```bash
   sudo systemctl start postgresql
   ```

2. **Неправильный пароль:**
   - Проверь `.env` файл
   - Или сбрось пароль: `sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'новый_пароль';"`

3. **База данных не создана:**
   ```bash
   sudo -u postgres createdb manga_bot
   ```

4. **Проблемы с правами:**
   ```bash
   sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE manga_bot TO postgres;"
   ```

