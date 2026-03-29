# payment-service

Микросервис асинхронной обработки платежей.

## Стек

- FastAPI + Pydantic v2
- SQLAlchemy 2.0 async + asyncpg + PostgreSQL
- RabbitMQ + FastStream
- Alembic

## Запуск (локальная разработка)

```bash
make env        # скопировать .env.example -> .env
make sync       # установить зависимости
make local-dev  # поднять postgres + rabbitmq, применить миграции
```

Затем в трёх терминалах:

```bash
make run-server   # API на :8000
make run-consumer # consumer (FastStream)
make run-outbox   # outbox processor
```

## Запуск (полный стек в Docker)

```bash
make env
make compose-up-full  # собрать и поднять всё
```

Миграции в этом случае нужно применить отдельно:

```bash
make migrate-up
```

## Тесты

```bash
make test
```

## API

Аутентификация: заголовок `X-API-Key` на всех `/api/v1/*` эндпоинтах.

```
POST /api/v1/payments
  Headers: X-API-Key, Idempotency-Key
  Body: { amount, currency (RUB|USD|EUR), description?, metadata?, webhook_url? }
  -> 202

GET /api/v1/payments/{id}
  Headers: X-API-Key
  -> 200

GET /api/healthcheck
  -> 200 { status: ok }
```

## Примеры

```bash
curl -X POST http://localhost:8000/api/v1/payments \
  -H "X-API-Key: secret-api-key" \
  -H "Idempotency-Key: $(uuidgen)" \
  -H "Content-Type: application/json" \
  -d '{"amount": "100.00", "currency": "RUB"}'

curl http://localhost:8000/api/v1/payments/<id> \
  -H "X-API-Key: secret-api-key"
```

RabbitMQ management: http://localhost:15672 (guest/guest)

Swagger: http://localhost:8000/docs

## Реализация требований

**Outbox** - платёж и outbox-запись пишутся в одной транзакции, отдельный процесс polling'ом читает непосланные и кладёт в брокер.

**Idempotency** - unique constraint в БД, при дубле ловим IntegrityError и возвращаем существующий платёж. Никакого check-then-insert.

**DLQ** - 3 nack подряд = сообщение уходит в dead letter очередь.

**Webhook** - 3 попытки, backoff 1/2/4s, фейл не роллбэчит платёж.

**Процессы** - api, consumer, outbox - три отдельных процесса из одной кодовой базы.
