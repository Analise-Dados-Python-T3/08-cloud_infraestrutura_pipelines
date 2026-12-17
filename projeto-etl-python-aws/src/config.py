from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    bucket: str
    raw_prefix: str
    processed_prefix: str
    glue_job_name: str
    region: str
    output_format: str
    poll_interval: int

def load_settings() -> Settings:
    required = ["S3_BUCKET", "GLUE_JOB_NAME"]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise ValueError(
            "Preencha no arquivo .env as variáveis obrigatórias: "
            + ", ".join(missing)
        )

    output_format = os.getenv("OUTPUT_FORMAT", "csv").lower()
    if output_format not in {"csv", "parquet"}:
        raise ValueError("OUTPUT_FORMAT deve ser 'csv' ou 'parquet'.")

    return Settings(
        bucket=os.environ["S3_BUCKET"],
        raw_prefix=os.getenv("S3_RAW_PREFIX", "livros-raw/").strip("/") + "/",
        processed_prefix=os.getenv("S3_PROCESSED_PREFIX", "livros-processed/").strip("/") + "/",
        glue_job_name=os.environ["GLUE_JOB_NAME"],
        region=os.getenv("AWS_DEFAULT_REGION", "us-east-1"),
        output_format=output_format,
        poll_interval=int(os.getenv("POLL_INTERVAL_SECONDS", "15")),
    )
