import os
import pathlib
import pytest
from alembic.config import Config
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

# 1. Configuração do Banco de Dados de Teste (MySQL)
# Usando variáveis do docker-compose.yml
DB_USER = os.getenv("DB_USER", "cakeuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "cakepass")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "bolodb_test") # Usamos um DB separado para testes

DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
os.environ["DATABASE_URL"] = DATABASE_URL

# 2. Execução das Migrações Alembic (Criação do Schema de Teste)
def _run_migrations(url: str):
    """Executa todas as migrações (upgrade head) no banco de dados de teste."""
    # Encontra o alembic.ini no diretório raiz
    app_dir = pathlib.Path(__file__).resolve().parent.parent.parent
    alembic_ini_path = app_dir / "alembic.ini"
    
    cfg = Config(str(alembic_ini_path))
    cfg.set_main_option("sqlalchemy.url", url)
    
    # Certifique-se de que o alembic/env.py esteja configurado para o dialeto 'mysql'
    command.upgrade(cfg, "head")

# Executa as migrações antes de qualquer teste
_run_migrations(DATABASE_URL)

# Importa a aplicação após a execução das migrações
from app.main import app
from app.db.session import engine, get_db

# 3. Fixtures de Sessão e Cliente
@pytest.fixture(scope="function")
def db_session():
    """
    Cria uma sessão de banco de dados para o teste, usando uma transação que é revertida
    (rollback) ao final para isolamento completo do teste.
    """
    connection = engine.connect()
    
    # Desabilita foreign key checks para truncar as tabelas
    connection.execute("SET FOREIGN_KEY_CHECKS=0")
    connection.execute("TRUNCATE TABLE orders")
    connection.execute("TRUNCATE TABLE clients")
    connection.execute("SET FOREIGN_KEY_CHECKS=1")
    connection.commit()
    
    trans = connection.begin()
    
    # Cria uma sessão atrelada à conexão de teste
    TestingSession = sessionmaker(bind=connection, autocommit=False, autoflush=False)
    session = TestingSession()
    
    try:
        yield session
    finally:
        session.close()
        try:
            trans.rollback() # Reverte todas as operações do teste
        except Exception:
            pass  # Ignora erros de rollback se a transação já foi fechada
        connection.close()

@pytest.fixture(autouse=True)
def override_get_db(db_session):
    """
    Sobrescreve a dependência get_db do FastAPI para usar a sessão isolada de teste.
    """
    def _get_db():
        try:
            yield db_session
        finally:
            # Não é necessário fechar/reverter aqui, pois o db_session fixture faz o rollback
            pass
            
    app.dependency_overrides[get_db] = _get_db
    yield # Executa o teste
    app.dependency_overrides.clear() # Limpa o override após o teste

@pytest.fixture
def client():
    """Retorna o TestClient do FastAPI para fazer requisições."""
    with TestClient(app) as c:
        yield c