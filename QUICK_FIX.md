# ⚡ Быстрое исправление ошибки подключения к БД

## 🔴 Проблема: PostgreSQL не установлен/не запущен

Ошибка `ConnectionRefusedError: [Errno 111] Connection refused` означает, что PostgreSQL недоступен.

## ✅ Решение (выбери один вариант):

### Вариант 1: Установить PostgreSQL (5 минут)

```bash
# 1. Установить PostgreSQL
sudo apt-get update
sudo apt-get install -y postgresql postgresql-contrib

# 2. Запустить PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# 3. Создать базу данных
sudo -u postgres createdb manga_bot

# 4. Установить пароль (замени 'твой_пароль' на свой)
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'твой_пароль';"

# 5. Обновить .env файл
nano .env
# Убедись, что там:
# DB_PASSWORD=твой_пароль

# 6. Инициализировать таблицы
source venv/bin/activate
python init_db.py

# 7. Запустить backend
./start_backend.sh
```

### Вариант 2: Использовать Docker (быстрее, если Docker установлен)

```bash
# 1. Запустить PostgreSQL в Docker
docker run --name manga_postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=manga_bot \
  -p 5432:5432 \
  -d postgres:15

# 2. Подождать 5 секунд, пока PostgreSQL запустится
sleep 5

# 3. Обновить .env (если нужно)
# DB_PASSWORD=postgres

# 4. Инициализировать таблицы
source venv/bin/activate
python init_db.py

# 5. Запустить backend
./start_backend.sh
```

### Вариант 3: Использовать готовый скрипт

```bash
# Запустить скрипт установки
./setup_postgres.sh

# Затем следовать инструкциям на экране
```

## 🧪 Проверка

После установки проверь:

```bash
# Проверить, что PostgreSQL запущен
sudo systemctl status postgresql

# Проверить подключение
sudo -u postgres psql -d manga_bot -c "SELECT 1;"
```

## ⚠️ Если всё равно не работает

1. **Проверь .env файл:**
   ```bash
   cat .env | grep DB_
   ```

2. **Проверь, что порт свободен:**
   ```bash
   netstat -tuln | grep 5432
   ```

3. **Проверь логи PostgreSQL:**
   ```bash
   sudo tail -f /var/log/postgresql/postgresql-*.log
   ```

---

**После исправления запусти:**
```bash
./start_backend.sh
```

