# OrderFlow

[![CI](https://github.com/quepum/OrderFlow/actions/workflows/ci.yml/badge.svg)](https://github.com/quepum/OrderFlow/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white)

OrderFlow — backend-сервис заказов и назначения курьеров.

## Структура проекта

```text
app/
├── api/              # роутеры и зависимости FastAPI
├── broker/           # RabbitMQ: события и publisher
├── core/             # config, security, exceptions, Redis
├── models/           # SQLAlchemy-модели
├── repositories/     # SQL-запросы
├── schemas/          # Pydantic-схемы
├── services/         # бизнес-логика
├── workers/          # RabbitMQ consumer
├── db.py             # engine и фабрика сессий
└── main.py           # сборка приложения, lifespan

alembic/              # миграции
scripts/              # create_admin
tests/                # pytest
Dockerfile
docker-compose.yaml
```

## Архитектура

```mermaid
flowchart LR
    Client[Client] --> API[FastAPI API]
    API --> DB[(PostgreSQL)]
    API --> Redis[(Redis)]
    API -->|order.created| MQ[(RabbitMQ)]
    MQ --> Worker[Order worker]
    Worker --> DB
    Worker --> Redis
    API -.->|JWT, RBAC| Client
```

## Быстрый старт

```bash
git clone https://github.com/quepum/OrderFlow.git
cd OrderFlow
cp .env.example .env
```

Сгенерируй jwt secret и вставь его в `.env` вместо плейсхолдера:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

```text
JWT_SECRET=<сгенерированное значение>
```

Запусти всё одной командой:

```bash
docker compose up --build
```

Compose поднимает:

- `postgres` — PostgreSQL;
- `redis` — Redis;
- `rabbitmq` — RabbitMQ + management UI;
- `migrate` — одноразовый `alembic upgrade head`;
- `api` — FastAPI на `http://localhost:8000`;
- `worker` — consumer очереди `order.created`.

Проверка:

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

Swagger: <http://localhost:8000/docs>  

Создай первого администратора:

```bash
docker compose exec api python -m scripts.create_admin --email admin@example.com
```

Скрипт попросит пароль. Для неинтерактивного запуска:

```bash
docker compose exec -e ADMIN_PASSWORD=password123 api \
  python -m scripts.create_admin --email admin@example.com
```

## Локальная разработка

```bash
poetry install --extras dev
cp .env.example .env
```

В `.env` для локального запуска используются `localhost`:

```text
DATABASE_URL=postgresql+asyncpg://orderflow:orderflow@localhost:5432/orderflow
REDIS_URL=redis://localhost:6379/0
RABBITMQ_URL=amqp://orderflow:orderflow@localhost:5672/
```

Подними инфраструктуру и примени миграции:

```bash
docker compose up -d postgres redis rabbitmq
alembic upgrade head
```

Запусти API:

```bash
uvicorn app.main:app --reload
```

В отдельном терминале — worker:

```bash
python -m app.workers.order_worker
```

Создай администратора:

```bash
python -m scripts.create_admin --email admin@example.com
```

## Переменные окружения

| Переменная | Назначение | Пример |
|---|---|---|
| `DATABASE_URL` | Подключение к PostgreSQL | `postgresql+asyncpg://orderflow:orderflow@localhost:5432/orderflow` |
| `REDIS_URL` | Подключение к Redis | `redis://localhost:6379/0` |
| `RABBITMQ_URL` | Подключение к RabbitMQ | `amqp://orderflow:orderflow@localhost:5672/` |
| `JWT_SECRET` | Секрет подписи JWT | случайная строка от 32 символов |
| `JWT_ALGORITHM` | Алгоритм JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Срок жизни access-токена | `60` |
| `POSTGRES_DB` | Имя БД для контейнера | `orderflow` |
| `POSTGRES_USER` | Пользователь БД | `orderflow` |
| `POSTGRES_PASSWORD` | Пароль БД | `orderflow` |

## API

Base URL: `http://localhost:8000`.

### Публичные

| Метод | Путь | Описание |
|---|---|---|
| `GET` | `/health` | Проверка живости |
| `POST` | `/auth/register` | Регистрация курьера |
| `POST` | `/auth/login` | Логин, form-data `username`/`password` |

### Пользователи и курьеры

| Метод | Путь | Роли | Описание |
|---|---|---|---|
| `GET` | `/users/me` | любой авторизованный | Текущий пользователь |
| `POST` | `/couriers` | admin, manager | Создать курьера вручную |
| `GET` | `/couriers` | admin, manager | Список курьеров |
| `GET` | `/couriers/{id}` | admin, manager | Курьер по id |
| `GET` | `/couriers/available` | admin, manager | Доступные курьеры |
| `POST` | `/couriers/me/heartbeat` | courier | Онлайн-heartbeat, TTL 60 сек |

### Заказы

| Метод | Путь | Роли | Описание |
|---|---|---|---|
| `POST` | `/orders` | admin, manager | Создать заказ |
| `GET` | `/orders` | admin, manager | Все заказы |
| `GET` | `/orders/my` | courier | Заказы текущего курьера |
| `GET` | `/orders/{id}` | admin, manager | Заказ по id |
| `POST` | `/orders/{id}/assign` | admin, manager | Назначить вручную |
| `POST` | `/orders/{id}/accept` | courier | Принять свой заказ |
| `POST` | `/orders/{id}/complete` | courier | Завершить свой заказ |
| `POST` | `/orders/{id}/cancel` | admin, manager | Отменить заказ |
| `GET` | `/orders/{id}/events` | admin, manager | История заказа |

### Пример: регистрация и heartbeat курьера

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"courier@example.com","password":"password123"}'
```

Регистрация создаёт пользователя с ролью `courier` и связанный профиль курьера.

Логин:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=courier@example.com&password=password123"
```

Ответ:

```json
{"access_token":"...","token_type":"bearer"}
```

Heartbeat:

```bash
curl -X POST http://localhost:8000/couriers/me/heartbeat \
  -H "Authorization: Bearer <token>"
```

### Пример: заказ

Логин администратора:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=password123"
```

Создание заказа:

```bash
curl -X POST http://localhost:8000/orders \
  -H "Authorization: Bearer <admin-token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Доставить документы"}'
```

Дальше worker назначит свободного онлайн-курьера.
Статус можно проверить:

```bash
curl http://localhost:8000/orders/1 \
  -H "Authorization: Bearer <admin-token>"
```

История:

```bash
curl http://localhost:8000/orders/1/events \
  -H "Authorization: Bearer <admin-token>"
```

## Жизненный цикл заказа

```mermaid
stateDiagram-v2
    [*] --> created
    created --> searching_courier
    created --> cancelled
    searching_courier --> assigned
    searching_courier --> cancelled
    assigned --> accepted
    assigned --> cancelled
    accepted --> completed
    completed --> [*]
    cancelled --> [*]
```

## Как происходит назначение

```mermaid
sequenceDiagram
    participant M as Manager
    participant A as FastAPI
    participant DB as PostgreSQL
    participant Q as RabbitMQ
    participant W as Worker

    M->>A: POST /orders
    A->>DB: INSERT order + order_event
    A->>Q: publish order.created
    A-->>M: 201 Created

    W->>Q: consume order.created
    W->>DB: SELECT order FOR UPDATE
    W->>DB: SELECT courier FOR UPDATE SKIP LOCKED
    W->>DB: UPDATE order, courier + events
    W-->>Q: ack
```

## Тесты

```bash
poetry run pytest -q
```

## Ограничения

Проект сделан как pet-проект, поэтому часть production-механик сознательно
пропущена:

- нет retry и DLQ для RabbitMQ;
- нет outbox: событие публикуется после коммита, возможен разрыв;
- нет structured logging, request-id и Prometheus-метрик;
- нет refresh-токенов, сброса пароля и 2FA;
- назначение выбирает первого доступного курьера; если он офлайн, вернётся
  `409`, даже если другой курьер онлайн;
- покрытие тестами минимальное, без теста на конкурентное назначение в pytest.

## Лицензия

MIT. См. [LICENSE](LICENSE).
