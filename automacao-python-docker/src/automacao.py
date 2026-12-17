import pandas as pd
import logging
from pathlib import Path
from datetime import datetime

# ==========================================
# 1. CONFIGURAÇÕES DO PROJETO
# ==========================================

# Diretórios dentro do container Docker
PASTA_ENTRADA = Path("/app/data")
PASTA_SAIDA = Path("/app/output")

# Cria a pasta de saída caso não exista
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

# Arquivo de log
ARQUIVO_LOG = PASTA_SAIDA / "execucao.log"


# ==========================================
# 2. CONFIGURAÇÃO DOS LOGS
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(ARQUIVO_LOG, encoding="utf-8"),
        logging.StreamHandler()
    ],
    force=True
)

logging.info("====================================")
logging.info("INICIANDO AUTOMACAO DE VENDAS")
logging.info("====================================")


# ==========================================
# 3. LEITURA DOS ARQUIVOS CSV
# ==========================================

try:

    # Localiza todos os arquivos CSV da pasta
    arquivos = list(PASTA_ENTRADA.glob("*.csv"))

    if not arquivos:
        raise FileNotFoundError(
            "Nenhum arquivo CSV encontrado na pasta data."
        )

    logging.info(f"Arquivos encontrados: {len(arquivos)}")

    # Lista para armazenar os DataFrames
    lista_vendas = []

    # Percorre todos os arquivos encontrados
    for arquivo in arquivos:

        logging.info(f"Lendo arquivo: {arquivo.name}")

        df = pd.read_csv(arquivo)

        # Adiciona os dados à lista
        lista_vendas.append(df)

    # Consolida todos os arquivos em um único DataFrame
    vendas = pd.concat(lista_vendas, ignore_index=True)

    logging.info(f"Total de registros: {len(vendas)}")


    # ==========================================
    # 4. TRANSFORMAÇÃO DOS DADOS
    # ==========================================

    # Converte a coluna de data
    vendas["data"] = pd.to_datetime(
        vendas["data"],
        errors="raise"
    )

    # Converte quantidade e valor unitário
    vendas["quantidade"] = pd.to_numeric(
        vendas["quantidade"],
        errors="raise"
    )

    vendas["valor_unitario"] = pd.to_numeric(
        vendas["valor_unitario"],
        errors="raise"
    )

    # Calcula o valor total de cada venda
    vendas["valor_total"] = (
        vendas["quantidade"] *
        vendas["valor_unitario"]
    )

    # Cria uma coluna com o mês da venda
    vendas["mes"] = vendas["data"].dt.strftime("%Y-%m")

    logging.info("Transformação dos dados concluída.")

    # ==========================================
    # 5. CÁLCULO DOS INDICADORES
    # ==========================================

    total_vendas = len(vendas)

    quantidade_itens = vendas["quantidade"].sum()

    faturamento_total = vendas["valor_total"].sum()

    ticket_medio = faturamento_total / total_vendas

    # Resumo geral
    resumo = pd.DataFrame([{
        "total_vendas": total_vendas,
        "quantidade_itens": quantidade_itens,
        "faturamento_total": faturamento_total,
        "ticket_medio": ticket_medio
    }])

    # Resumo mensal
    resumo_mensal = (
        vendas.groupby("mes")
        .agg(
            total_vendas=("id_venda", "count"),
            quantidade_itens=("quantidade", "sum"),
            faturamento=("valor_total", "sum")
        )
        .reset_index()
    )

    logging.info("Indicadores calculados.")


    # ==========================================
    # 6. EXPORTAÇÃO DOS RESULTADOS
    # ==========================================

    # Exporta as vendas consolidadas
    vendas.to_csv(
        PASTA_SAIDA / "vendas_consolidadas.csv",
        index=False
    )

    # Exporta o resumo geral
    resumo.to_csv(
        PASTA_SAIDA / "resumo_geral.csv",
        index=False
    )

    # Exporta o resumo mensal
    resumo_mensal.to_csv(
        PASTA_SAIDA / "resumo_mensal.csv",
        index=False
    )

    logging.info("Relatórios exportados com sucesso.")


    # ==========================================
    # 7. EXIBIÇÃO DOS RESULTADOS
    # ==========================================

    print("\n========== RESULTADO DA AUTOMACAO ==========")

    print(f"Total de vendas: {total_vendas}")

    print(f"Quantidade de itens: {quantidade_itens}")

    print(f"Faturamento: R$ {faturamento_total:,.2f}")

    print(f"Ticket médio: R$ {ticket_medio:,.2f}")

    print("\nResumo mensal:")

    print(resumo_mensal.to_string(index=False))

    print("\n============================================")

    logging.info("AUTOMACAO FINALIZADA COM SUCESSO.")


except Exception as erro:

    logging.exception(f"ERRO NA AUTOMACAO: {erro}")

    raise
