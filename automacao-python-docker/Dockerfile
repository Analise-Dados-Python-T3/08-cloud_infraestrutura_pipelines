# Imagem base, utilizando o Python
FROM python:3.12-slim

# Diretório de trabalho dentro do container
WORKDIR /app

# Copia do arquivo de dependencias/bibliotecas
COPY requirements.txt .

# Instala as dependencias
RUN pip install -r requirements.txt

# Copia pasta de execucao da aplicação
COPY src/ ./src/

# Cria os diretórios utilizados na aplicação
RUN mkdir -p /app/data /app/output

# Comando executado quando o container inicia
CMD ["python", "-u", "src/automacao.py"]