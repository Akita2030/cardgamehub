# CardGameHub

Платформа для проведения карточных онлайн-игр с поддержкой игровых сессий, матчмейкинга, состояния игры, чатов и событийной архитектуры.

## 🎯 Описание

CardGameHub - это современная платформа для проведения карточных игр в реальном времени. Поддерживает такие игры как UNO, Мафия, Покер и другие. Платформа обеспечивает:

- **Реальное время**: WebSocket соединения через Centrifugo
- **Матчмейкинг**: Автоматический поиск игроков
- **Чат**: Встроенный чат для каждой игры
- **Состояние игры**: Сохранение и восстановление состояния
- **Аутентификация**: JWT токены
- **Масштабируемость**: Асинхронная архитектура

## 🏗️ Архитектура

### Технологический стек

- **Backend**: Python 3.11+, FastAPI, async/await
- **База данных**: PostgreSQL (async SQLAlchemy)
- **Кеш**: Redis
- **WebSocket**: Centrifugo
- **Асинхронные задачи**: Celery
- **Контейнеризация**: Docker, Docker Compose
- **Архитектура**: DDD + Clean Architecture

### Структура проекта

```
app/
├── domain/                 # Доменный слой
│   ├── entities/          # Доменные сущности
│   ├── repositories/      # Интерфейсы репозиториев
│   └── services/          # Доменные сервисы
├── application/           # Слой приложения
│   └── use_cases/        # Use cases
├── infrastructure/        # Инфраструктурный слой
│   ├── database/         # База данных
│   ├── repositories/     # Реализации репозиториев
│   ├── services/         # Внешние сервисы
│   └── celery/           # Celery задачи
└── api/                  # API слой
    ├── routes/           # API роуты
    └── schemas/          # API схемы
```

## 🚀 Быстрый старт

### Предварительные требования

- Docker и Docker Compose
- Python 3.11+
- Git

### Установка и запуск

1. **Клонируйте репозиторий**
   ```bash
   git clone <repository-url>
   cd cardgamehub
   ```

2. **Настройте переменные окружения**
   ```bash
   cp venv.example venv
   # Отредактируйте venv файл с вашими настройками
   ```

3. **Запустите с помощью Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Проверьте статус**
   ```bash
   docker-compose ps
   ```

### Локальная разработка

1. **Создайте виртуальное окружение**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # или
   venv\Scripts\activate     # Windows
   ```

2. **Установите зависимости**
   ```bash
   pip install -r requirements.txt
   ```

3. **Настройте базу данных**
   ```bash
   # Запустите PostgreSQL и Redis локально или через Docker
   docker-compose up postgres redis -d
   ```

4. **Запустите приложение**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Документация

После запуска приложения, API документация доступна по адресам:

- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc
- **OpenAPI JSON**: http://localhost:8001/openapi.json

### Основные эндпоинты

#### Аутентификация
- `POST /api/v1/auth/register` - Регистрация пользователя
- `POST /api/v1/auth/login` - Вход пользователя

#### Игры
- `GET /api/v1/games/` - Список игр
- `POST /api/v1/games/` - Создание игры
- `GET /api/v1/games/{game_id}` - Получение игры
- `POST /api/v1/games/{game_id}/join` - Присоединение к игре
- `POST /api/v1/games/{game_id}/leave` - Выход из игры
- `POST /api/v1/games/{game_id}/ready` - Установка готовности
- `POST /api/v1/games/{game_id}/start` - Начало игры

## WebSocket API

### Подключение к Centrifugo

```javascript
import { Centrifuge } from 'centrifuge';

const centrifuge = new Centrifuge('ws://localhost:8000/connection/websocket');

// Подключение к каналу игры
const gameChannel = centrifuge.subscribe(`game:${gameId}`);
gameChannel.on('publish', function(ctx) {
    console.log('Game update:', ctx.data);
});

// Подключение к чату
const chatChannel = centrifuge.subscribe(`chat:${gameId}`);
chatChannel.on('publish', function(ctx) {
    console.log('Chat message:', ctx.data);
});
```

### Типы событий

#### Игровые события
- `player_joined` - Игрок присоединился
- `player_left` - Игрок вышел
- `game_started` - Игра началась
- `game_finished` - Игра завершилась
- `game_update` - Обновление состояния игры

#### Чат события
- `message` - Новое сообщение в чате

## 🧪 Тестирование

### Запуск тестов

```bash
# Все тесты
pytest

# С покрытием
pytest --cov=app

# Асинхронные тесты
pytest --asyncio-mode=auto
```

### Структура тестов

```
tests/
├── unit/              # Модульные тесты
├── integration/       # Интеграционные тесты
└── e2e/              # End-to-end тесты
```

## Docker

### Сборка образа

```bash
docker build -t cardgamehub .
```

### Запуск контейнеров

```bash
# Все сервисы
docker-compose up -d

# Только база данных и Redis
docker-compose up postgres redis -d

# Логи
docker-compose logs -f app
```

## 🔧 Конфигурация

### Переменные окружения

```bash
# База данных
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=cardgamehub
POSTGRES_PASSWORD=password
POSTGRES_DB=cardgamehub

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# JWT
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Centrifugo
CENTRIFUGO_HOST=localhost
CENTRIFUGO_PORT=8000
CENTRIFUGO_API_KEY=your-centrifugo-api-key

# Celery
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2
```

## Мониторинг

### Health checks

- **Приложение**: http://localhost:8001/health
- **Centrifugo**: http://localhost:8000/health

### Логи

```bash
# Логи приложения
docker-compose logs -f app

# Логи Celery
docker-compose logs -f celery_worker

# Логи базы данных
docker-compose logs -f postgres
```

## Безопасность

- JWT токены для аутентификации
- Хеширование паролей с bcrypt
- CORS настройки
- Валидация входных данных
- Rate limiting (планируется)



### CI/CD

Пример GitHub Actions workflow:

```yaml
name: Deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to server
        run: |
          # Ваши команды развертывания
```



## Лицензия

Этот проект лицензирован под MIT License - см. файл [LICENSE](LICENSE) для деталей.

## Поддержка

Если у вас есть вопросы или проблемы:

- Создайте Issue в GitHub
- Напишите на email: aktanborkoev@gmail.com


