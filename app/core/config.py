from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    # --- Configurações do Banco de Dados (MySQL) ---
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306 # Porta padrão do MySQL
    DB_USER: str = "root" # Usuário padrão do XAMPP
    DB_PASSWORD: str = "" # Senha padrão do XAMPP
    DB_NAME: str = "bolodb" # Nome do seu novo banco
    
    # URL completa do banco de dados (opcional para sobrescrever)
    DATABASE_URL: Optional[str] = None
    
    # --- Configurações de Mensageria (Broker) ---
    # Necessário para o EventPublisher (pode ser RabbitMQ, Kafka, etc.)
    BROKER_URL: str = "amqp://guest:guest@localhost:5672/" # Default para RabbitMQ local

    # --- Configurações de Segurança (mantidas, se for adicionar Autenticação) ---
    SECRET_KEY: str = "dev-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def sync_database_url(self) -> str:
        """
        Gera a URL de conexão síncrona para o SQLAlchemy, usando o driver MySQL/Pymysql.
        """
        if self.DATABASE_URL:
            return self.DATABASE_URL
        # O driver "mysql+pymysql" é o padrão recomendado para uso síncrono com MySQL no Python
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

settings = Settings()