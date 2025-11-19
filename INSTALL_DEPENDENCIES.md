# 📦 Установка зависимостей

## ✅ Проблема решена!

Были обнаружены и исправлены недостающие зависимости:
- `pdf2image==1.17.0` - для конвертации PDF в изображения
- `python-multipart==0.0.9` - для работы с Form data в FastAPI

## 🔧 Установка Python зависимостей

```bash
# Активировать виртуальное окружение
source venv/bin/activate

# Установить все зависимости
pip install -r requirements.txt
```

## 🖥️ Системные зависимости

### Для pdf2image нужен Poppler

`pdf2image` требует системную библиотеку `poppler-utils` для работы с PDF файлами.

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

**Fedora/RHEL:**
```bash
sudo dnf install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

**Проверка установки:**
```bash
pdftoppm -v  # Должна вывести версию
```

### PostgreSQL

Если PostgreSQL не установлен:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**Создание базы данных:**
```bash
sudo -u postgres psql
CREATE DATABASE manga_bot;
CREATE USER your_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE manga_bot TO your_user;
\q
```

## ✅ Проверка установки

```bash
# Проверить Python зависимости
source venv/bin/activate
python3 -c "from backend.main import app; print('✅ OK')"

# Проверить системные зависимости
pdftoppm -v
psql --version
```

## 🚀 Теперь можно запускать!

```bash
# Из корня проекта (НЕ из папки backend!)
cd "/home/zxsad1212/startup/Manga_bot (2)"

# Запустить backend
./start_backend.sh

# Или вручную
source venv/bin/activate
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## ⚠️ Важно!

**Запускать нужно из корня проекта**, а не из папки `backend/`!

Правильно:
```bash
cd "/home/zxsad1212/startup/Manga_bot (2)"
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Неправильно:
```bash
cd "/home/zxsad1212/startup/Manga_bot (2)/backend"
uvicorn backend.main:app --host 0.0.0.0 --port 8000  # ❌ Ошибка!
```

