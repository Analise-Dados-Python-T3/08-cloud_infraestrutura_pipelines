from pathlib import Path
import pandas as pd

from src.config import load_settings
from src.aws_clients import create_clients
from src.s3_service import upload_csv, download_latest_output
from src.glue_service import start_job, wait_for_job

ROOT = Path(__file__).resolve().parents[1]

def main():
    settings = load_settings()
    input_csv = ROOT / "data" / "livros_adicionais_v2.csv"
    output_dir = ROOT / "output"

    s3_client, glue_client = create_clients(settings)

    print("\n[1/5] Enviando novo CSV para o S3...")
    uploaded_key = upload_csv(
        s3_client, input_csv, settings.bucket, settings.raw_prefix
    )

    print("\n[2/5] Iniciando o Glue Job de livros...")
    run_id = start_job(glue_client, settings.glue_job_name)

    print("\n[3/5] Aguardando o processamento...")
    wait_for_job(
        glue_client,
        settings.glue_job_name,
        run_id,
        settings.poll_interval
    )

    print("\n[4/5] Baixando o arquivo mais recente de livros-processed...")
    result_file = download_latest_output(
        s3_client,
        settings.bucket,
        settings.processed_prefix,
        settings.output_format,
        output_dir
    )

    print("\n[5/5] Conferindo o resultado com Pandas...")
    if settings.output_format == "csv":
        df = pd.read_csv(result_file)
    else:
        df = pd.read_parquet(result_file)

    print(df.head(10).to_string(index=False))
    print(f"\nQuantidade de linhas baixadas: {len(df)}")
    print(f"Arquivo enviado nesta execução: s3://{settings.bucket}/{uploaded_key}")

if __name__ == "__main__":
    main()
