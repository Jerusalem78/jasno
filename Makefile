.PHONY: up down build restart logs ps db-shell clean

up:
	docker compose up --build -d

down:
	docker compose down

build:
	docker compose build

restart:
	docker compose restart

logs:
	docker compose logs -f

ps:
	docker compose ps

db-shell:
	docker compose exec db psql -U "$${DATABASE_USERNAME:-postgres}" -d "$${DATABASE_NAME:-jasno}"

clean:
	docker compose down -v
