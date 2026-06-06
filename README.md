Вот тебе нормальный, аккуратный **README.md**, который можно сразу класть в проект 👇

---

# 📂 DownloadWatcher

Автоматический наблюдатель за папкой `Downloads`, который:

* отслеживает загрузку файлов в реальном времени
* ждёт завершения скачивания (без `.part` и временных файлов)
* автоматически сортирует файлы по папкам
* переименовывает файлы (например `SpotiDown.App - ...`)
* логирует все действия в файл
* работает в фоне (через Task Scheduler / pythonw)

---

# 🚀 Возможности

## 📡 Мониторинг загрузок

Отслеживает изменения в папке:

```
C:\Users\<user>\Downloads
```

---

## ⏳ Определение завершённой загрузки

Скрипт игнорирует:

* `.part`
* `.crdownload`
* `.tmp`

И ждёт, пока файл перестанет изменяться.

---

## 🧠 Умное ожидание готовности

Файл считается готовым, если:

* его размер стабилен несколько секунд
* он больше не блокируется системой

---

## 🧹 Автоочистка имени

Удаляет префиксы вроде:

```
SpotiDown.App - SONG NAME.mp3
```

➡ становится:

```
SONG NAME.mp3
```

---

## 📁 Автосортировка

Файлы автоматически перемещаются:

| Тип                  | Папка        |
| -------------------- | ------------ |
| PDF, DOCX, TXT, XLSX | Documents    |
| EXE, MSI             | Installation |
| JPG, PNG, GIF        | Images       |
| MP4, MKV, AVI        | Video        |
| ZIP, RAR             | Archives     |
| MP3, WAV, FLAC       | Music        |
| другое               | Others       |

---

## 📝 Логирование

Все события записываются в:

```
Downloads/file_mover.log
```

Пример:

```
[06.06.2026 12:30:12] [READY] file.txt
[06.06.2026 12:30:12] [MOVE] file.txt -> Documents/file.txt
```

---

# ⚙️ Установка

## 1. Клонирование проекта

```bash
git clone <repo-url>
cd DownloadWatcher
```

---

## 2. Создание виртуального окружения

Перед запуском обязательно создать venv:

```bash
python -m venv .venv
```

---

## 3. Активация окружения

### Windows (PowerShell)

```bash
.venv\Scripts\Activate.ps1
```

### Windows (CMD)

```bat
.venv\Scripts\activate.bat
```

---

## 4. Установка зависимостей

После активации окружения:

```bash
pip install -r requirements.txt
```

---

## 5. Запуск

### Обычный режим

```bash
python main.py
```

### Фоновый режим (Windows)

```bash
pythonw main.py
```

---

# 🧠 Важно

* обязательно использовать виртуальное окружение `.venv`
* `watchdog` — единственная обязательная зависимость
* без активации venv скрипт может использовать глобальный Python и ломаться

---

# 🚀 Быстрая установка одной командой

```bash
python -m venv .venv && .venv\Scripts\activate && pip install watchdog
```

---

# 🖥 Запуск в фоне (Windows)

## Вариант 1 — Task Scheduler (рекомендуется)

Создать задачу:

* Trigger: **At log on**
* Action:

```text
pythonw.exe main.py
```

---

## Вариант 2 — через .bat

```bat
@echo off
cd /d "%~dp0"
start "" /b .\.venv\Scripts\pythonw.exe main.py
```

---

## Вариант 3 — сервис через schtasks (авто)

Используй `.bat` менеджер:

* Install
* Start
* Stop
* Uninstall
* Status

---

# 🔥 Архитектура

```
watchdog Observer
        ↓
FileSystemEventHandler
        ↓
DownloadProcessor
        ↓
wait_until_ready()
        ↓
FileOrganizer
        ↓
safe_move()
```

---

# 🧠 Особенности реализации

* потокобезопасность (`threading.Lock`)
* защита от повторной обработки файлов
* ожидание стабильного размера файла
* защита от временных файлов
* игнор лог-файла самого скрипта

---

# ⚠️ Важно

* Скрипт рассчитан на Windows
* Использует `pythonw.exe` для работы в фоне
* Не выводит GUI
* Все ошибки пишутся в лог

---
