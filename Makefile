.PHONY: help env sync compose-up compose-down compose-up-full compose-down-full migrate-up migrate-create migrate-down local-dev run-server run-consumer run-outbox format test

include .env
export

.SILENT:
help: ## Показать справку
	awk 'BEGIN {FS = ":.*##"; printf "Usage:\n  make \033[36m<target>\033[0m\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) }' $(MAKEFILE_LIST)

env: ## Скопировать .env.example -> .env
	cp .env.example .env

sync: ## Установить зависимости
	uv sync

compose-up: ## Поднять инфраструктуру (postgres, rabbitmq)
	docker compose -f docker-compose.dev.yml up -d --wait

compose-down: ## Остановить инфраструктуру
	docker compose -f docker-compose.dev.yml down

compose-up-full: ## Поднять полный стек (postgres, rabbitmq, api, consumer, outbox)
	docker compose up -d --wait

compose-down-full: ## Остановить полный стек
	docker compose down

migrate-up: ## Применить миграции
	uv run alembic upgrade head

migrate-create: ## Создать миграцию (make migrate-create n="name")
ifndef n
	$(error n is required. Usage: make migrate-create n="name")
endif
	uv run alembic revision --autogenerate -m "$(n)"

migrate-down: ## Откатить последнюю миграцию
	uv run alembic downgrade -1

local-dev: compose-up migrate-up ## Поднять инфраструктуру и применить миграции
	@echo "Infrastructure ready. Run in separate terminals:"
	@echo "  make run-server"
	@echo "  make run-consumer"
	@echo "  make run-outbox"

run-server: ## Запустить API сервер локально (:8000)
	uv run uvicorn src.app.fastapi:app --host 0.0.0.0 --port 8000 --reload

run-consumer: ## Запустить consumer локально
	uv run faststream run src.app.consumer:app --reload

run-outbox: ## Запустить outbox processor локально
	uv run python -m src.app.outbox

format: ## Форматировать код
	uv run ruff check --fix .
	uv run ruff format .

test: ## Запустить тесты
	uv run pytest -v
