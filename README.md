# 💝 Anonymous Valentines Bot

Discord-бот для анонимной отправки валентинок внутри одного сервера.

## 🌟 Возможности

- 💌 **Анонимная отправка** валентинок с текстом и изображениями
- 🎨 **Настраиваемые цвета** embed-сообщений
- 📊 **Система лимитов** с настройкой максимального количества отправок
- ⏰ **Кулдаун 72 часа** на повторную отправку одному и тому же пользователю
- 🚀 **Bypass-система** для пользователей без ограничений
- 📈 **Подробная статистика** отправленных/полученных валентинок
- ⚙️ **Гибкая настройка** через slash-команды
- 🐳 **Docker-ready** для простого развертывания

## 📋 Требования

- Python 3.13+
- Docker и Docker Compose (для контейнеризации)
- Discord Bot Token

## 🏗️ Архитектура

Проект следует **Layered Architecture** с четким разделением ответственности:

```
Discord Layer (Cogs)
        ↓
Service Layer (Business Logic)
        ↓
Repository Layer (Data Access)
        ↓
Database (SQLite)
```

### Структура проекта

```
valen/
├── bot/
│   ├── config/          # Конфигурация (YAML)
│   ├── core/            # Базовая инфраструктура
│   ├── services/        # Бизнес-логика
│   ├── repositories/    # Доступ к данным
│   └── cogs/            # Discord команды
├── data/                # База данных и файлы
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

## 🚀 Установка

### Метод 1: Docker Compose (рекомендуется)

1. **Клонируйте репозиторий:**

   ```bash
   git clone <repository-url>
   cd valen
   ```

2. **Создайте файл `.env`:**

   ```bash
   cp .env.example .env
   ```

3. **Добавьте токен Discord бота в `.env`:**

   ```env
   DISCORD_TOKEN=your_actual_bot_token_here
   ```

4. **Запустите бота:**

   ```bash
   docker compose up --build
   ```

### Метод 2: Локальный запуск

1. **Установите зависимости с помощью `uv`:**

   ```bash
   pip install uv
   uv sync
   ```

2. **Создайте `.env` файл (см. выше)**

3. **Запустите бота:**

   ```bash
   uv run python -m bot
   ```

## 🎮 Команды

### `/send` - Отправка валентинки

Отправить анонимную валентинку пользователю.

**Параметры:**

- `user` - Получатель валентинки
- `text` - Текст поздравления
- `image` (опционально) - Изображение (макс. 8MB)
- `color` (опционально) - Цвет embed (название или HEX)

**Примеры:**

```
/send user:@Username text:"С днем святого Валентина!"
/send user:@Username text:"Ты прекрасна!" color:розовый
/send user:@Username text:"Будь моей валентинкой" image:[файл] color:#FF6B9A
```

**Поддерживаемые цвета:**

- Русские: красный, синий, голубой, зеленый, розовый, фиолетовый, бирюзовый, оранжевый, желтый, белый, черный
- English: red, blue, green, pink, purple, cyan, orange, yellow, white, black
- HEX: #FF0000 или сокращенно #F00

### `/stats` - Статистика

#### `/stats global`

Глобальная статистика по всем валентинкам за:

- Последний час
- 24 часа
- 30 дней
- Год

#### `/stats user`

Статистика для конкретного пользователя (отправлено/получено).

### `/settings` - Настройки (только для админов)

#### `/settings view`

Просмотр всех настроек с пагинацией по страницам.

#### `/settings enable [action]`

Включить/выключить бота.

```
/settings enable action:enable   # Включить
/settings enable action:disable  # Выключить
```

#### `/settings channel [channel]`

Установить или просмотреть канал для отправки валентинок.

```
/settings channel channel:#valentines  # Установить
/settings channel                      # Просмотр текущего
```

#### `/settings color [value]`

Установить цвет по умолчанию для embed.

```
/settings color value:розовый
/settings color value:#FF6B9A
/settings color  # Просмотр текущего
```

#### `/settings admin [user]`

Добавить/удалить администратора (toggle).

```
/settings admin user:@Username  # Toggle статус
/settings admin                 # Список админов
```

#### `/settings limit count [value]`

Установить глобальный лимит отправок.

```
/settings limit count value:10  # Установить лимит
/settings limit count           # Просмотр текущего
```

#### `/settings limit bypass [user]`

Добавить/удалить пользователя из списка без лимитов.

```
/settings limit bypass user:@Username  # Toggle bypass
/settings limit bypass                 # Список bypass
```

#### `/settings limit get [user]`

Узнать количество отправленных валентинок пользователем.

```
/settings limit get user:@Username
```

#### `/settings limit reset [user]`

Сбросить лимит пользователя или всех пользователей.

```
/settings limit reset user:@Username  # Сброс для пользователя
/settings limit reset                 # Сброс для ВСЕХ (с подтверждением)
```

## ⚙️ Конфигурация

Настройки хранятся в `data/settings.yaml` и создаются автоматически при первом запуске:

```yaml
enabled: true                # Включен ли бот
target_channel_id: null      # ID канала для валентинок
default_color: 0x00FF00      # Цвет по умолчанию (hex)
max_limit: 5                 # Глобальный лимит на пользователя
admins: []                   # Список ID администраторов
bypass_users: []             # Список ID без лимитов
```

## 🔒 Правила и ограничения

1. **Лимиты отправки:** По умолчанию 5 валентинок на пользователя (настраивается)
2. **Кулдаун:** 72 часа между отправками одному и тому же получателю
3. **Bypass-пользователи:** Игнорируют ОБА ограничения (и лимит, и кулдаун)
4. **Размер файлов:** Максимум 8MB для изображений
5. **Запреты:**
   - Нельзя отправить валентинку самому себе
   - Нельзя отправить валентинку боту

## 📊 База данных

SQLite база данных (`data/valentines.db`) с двумя таблицами:

### `valentines`

Журнал всех отправленных валентинок:

- Уникальный UUID для каждой валентинки
- Timestamp (ISO 8601 UTC)
- ID отправителя и получателя
- Текст сообщения
- Путь к файлу (если есть)
- Цвет embed

### `user_limits`

Счетчики отправок для контроля лимитов:

- User ID
- Количество отправленных валентинок

## 🛠️ Разработка

### Стек технологий

- **Python 3.13+**
- **disnake** - Discord API библиотека
- **aiosqlite** - Async SQLite
- **PyYAML** - Конфигурация
- **python-dotenv** - Переменные окружения
- **uv** - Управление зависимостями

### Запуск в режиме разработки

```bash
# Синхронизация зависимостей
uv sync

# Запуск бота
uv run python -m bot

# Проверка типов (опционально)
uv run mypy bot/
```

### Логирование

Логи выводятся в stdout с форматом:

```
YYYY-MM-DD HH:MM:SS | LEVEL    | logger_name | message
```

Уровень логирования: INFO (можно изменить в `bot/main.py`)

## 🐋 Docker

### Сборка образа

```bash
docker build -t valentine-bot .
```

### Запуск контейнера

```bash
docker run -d \
  --name valentine-bot \
  --restart always \
  -v $(pwd)/data:/app/data \
  --env-file .env \
  valentine-bot
```

### Docker Compose

```bash
# Запуск
docker compose up -d

# Остановка
docker compose down

# Просмотр логов
docker compose logs -f

# Пересборка
docker compose up --build -d
```

## 📝 Лицензия

Проект разработан для частного использования.

## 🤝 Поддержка

При возникновении проблем:

1. Проверьте логи: `docker compose logs -f`
2. Убедитесь что токен Discord правильный
3. Проверьте права бота на сервере (нужны права на отправку сообщений, добавление embed, загрузку файлов)
4. Убедитесь что целевой канал настроен через `/settings channel`

## 🎉 Happy Valentine's Day! 💝
