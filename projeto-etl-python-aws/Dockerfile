FROM python:3.12-slim

# Diretório de trabalho dentro do container
WORKDIR /app

# Copia e instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código Python
COPY src/ ./src/

# Cria diretórios usados pelo programa
RUN mkdir -p /app/data /app/output

# Comando executado quando o container iniciar
CMD ["python", "-m", "src.main"]

