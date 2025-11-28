from fastapi import FastAPI
from contextlib import asynccontextmanager # Importa o padrão moderno de inicialização
from app.db.session import init_db # Importa a função de inicialização
from app.api.routes import client_router, order_router
from app.core.config import settings

# 3. Middleware/Eventos de Inicialização - Usando lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Função de inicialização e desligamento da aplicação (lifespan).
    Garante que o DB seja inicializado antes do servidor aceitar requisições.
    """
    # 3.1. Lógica de Startup (antes do yield)
    try:
        init_db()
        print("INFO: Tabelas do MySQL/MariaDB criadas com sucesso (Client e Order).")
    except Exception as e:
        # A aplicação deve parar se o DB falhar na inicialização
        print(f"ERRO CRÍTICO: Falha ao inicializar o banco de dados. Detalhe: {e}")
        # Em produção, você pode querer re-raise o erro ou forçar a saída

    yield # A partir deste ponto, o servidor aceita requisições

    # 3.2. Lógica de Shutdown (após o yield)
    # Aqui, você colocaria a lógica para fechar conexões abertas (ex: pool de DB, conexão com Broker)
    print("INFO: Aplicação desligando...")


# 1. Configuração do FastAPI
app = FastAPI(
    title="Cake Orders API (FastAPI, SQLAlchemy, Mensageria)",
    version="1.0.0",
    description="API para gerenciar clientes e pedidos de bolo, com publicação de eventos.",
    lifespan=lifespan, # Usa o novo context manager
)

# 2. Inclusão das Rotas
app.include_router(client_router.router)
app.include_router(order_router.router)

# Endpoint de saúde da aplicação
@app.get("/", tags=["Root"])
def read_root():
    """Endpoint de saúde da aplicação."""
    return {"message": "Bem-vindo à API de Pedidos de Bolo."}