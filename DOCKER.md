# Docker запуск (полностью без локального Python)

## 1) Поднять базы + API

```powershell
docker compose up -d postgres clickhouse api
```

API будет доступен на `http://127.0.0.1:8000/docs`.

Если базы/схемы не применились (из‑за уже существующих volumes), сброс:

```powershell
docker compose down -v
docker compose up -d postgres clickhouse api
```

## 2) Генерация тестовых данных в Postgres

```powershell
docker compose --profile etl run --rm etl python etl/generate_data.py
```

## 3) Трансформация в `fact_lots_cleaned`

```powershell
docker compose --profile etl run --rm etl python etl/transform.py
```

## 4) Загрузка в ClickHouse (`procurement.fact_lots`)

```powershell
docker compose --profile etl run --rm etl python etl/load_clickhouse.py
```

## 5) Примечания по конфигу

- Postgres/ClickHouse хосты берутся из env (`POSTGRES_HOST`, `CLICKHOUSE_HOST`) и в Docker по умолчанию настроены на сервисы `postgres`/`clickhouse`.
- Ключи для LLM/ingest лежат в `.env` и подхватываются через `env_file` в `docker-compose.yml`.
