# Makefile - Cake Orders API (FastAPI + SQLAlchemy + MySQL + RabbitMQ)
# ===================================================
# Requisitos:
#   - docker e docker compose
# Assumptions:
#   - docker-compose.yml na raiz com serviços: api, db, broker
#   - api expõe FastAPI em 0.0.0.0:8000
#
# Alvos:
#   make up            -> build + sobe stack
#   make logs          -> segue logs do app
#   make down          -> para e remove containers e volumes
#   make rebuild       -> rebuild sem cache e sobe
#   make ps            -> lista containers
#   make mysql         -> abre shell mysql no container do db
# ===================================================

COMPOSE := docker compose
APP := api
DB := db
HOST ?= http://localhost:8000

# Variáveis de DB (puxadas do docker-compose/default)
MYSQL_USER := cakeuser
MYSQL_DB := bolodb

up:
	$(COMPOSE) up -d --build
	@echo "API em: $(HOST)"
	@echo "Swagger UI: $(HOST)/docs"
	@echo "RabbitMQ Admin (Web UI): http://localhost:15672 (user: guest, pass: guest)"

logs:
	$(COMPOSE) logs -f $(APP)

down:
	$(COMPOSE) down -v

rebuild:
	$(COMPOSE) build --no-cache
	$(COMPOSE) up -d

ps:
	$(COMPOSE) ps

# Alvo para conectar ao contêiner MySQL
mysql:
	$(COMPOSE) exec $(DB) mysql -u $(MYSQL_USER) -p -D $(MYSQL_DB)

# === Tests ===
# Nota: Adaptei o comando de teste para usar as variáveis do MySQL
.PHONY: test test-verbose test-clean

test:
	$(COMPOSE) up -d $(DB) broker # Garante DB e Broker rodando
	$(COMPOSE) run --rm -e DATABASE_URL=mysql+pymysql://$(MYSQL_USER):cakepass@$(DB):3306/bolodb_test $(APP) pytest -q

test-verbose:
	$(COMPOSE) up -d $(DB) broker
	$(COMPOSE) run --rm -e DATABASE_URL=mysql+pymysql://$(MYSQL_USER):cakepass@$(DB):3306/bolodb_test $(APP) pytest -vv

test-clean:
	$(COMPOSE) down -v