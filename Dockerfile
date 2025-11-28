FROM python:3.11-slim

WORKDIR /app

# Configurações de ambiente Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    # Configura a porta padrão para o contêiner
    API_PORT=8000 

# Instalação de dependências do sistema necessárias para compilar pacotes (como bcrypt, se fosse usado, ou pacotes do MySQL se estivesse usando driver C, mas essencial para wheel)
# Manteremos um conjunto básico de build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential python3-dev pkg-config curl \
    # Dependência para o driver MySQL puro (se fosse necessário) seria `libmysqlclient-dev`, mas pymysql é puro Python.
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip install --upgrade pip setuptools wheel

# Copia requirements.txt e instala
COPY requirements.txt .
# Inclua pymysql no requirements.txt (assumindo que já está ou será adicionado)
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação
COPY . .

EXPOSE 8000

# Comando para iniciar a API
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]