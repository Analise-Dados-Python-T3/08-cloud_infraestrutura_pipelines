from pathlib import Path
from datetime import datetime
import re

def upload_csv(s3_client, local_file: Path, bucket: str, raw_prefix: str) -> str:
    if not local_file.exists():
        raise FileNotFoundError(f"CSV não encontrado: {local_file}")

    # Nome único para preservar o histórico de arquivos enviados.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_stem = re.sub(r"[^A-Za-z0-9_-]", "_", local_file.stem)
    key = f"{raw_prefix}{safe_stem}_{timestamp}{local_file.suffix.lower()}"

    s3_client.upload_file(str(local_file), bucket, key)
    print(f"Upload concluído: s3://{bucket}/{key}")
    return key


def find_latest_output(s3_client, bucket: str, prefix: str) -> dict:
    paginator = s3_client.get_paginator("list_objects_v2")

    candidates = []

    for page in paginator.paginate(
        Bucket=bucket,
        Prefix=prefix
    ):
        for obj in page.get("Contents", []):

            key = obj["Key"]
            name = key.rsplit("/", 1)[-1]

            # Ignora arquivos auxiliares e objetos vazios
            if name.startswith("_") or name.startswith("."):
                continue

            if obj["Size"] == 0:
                continue

            candidates.append(obj)

    if not candidates:
        raise FileNotFoundError(
            f"Nenhum arquivo encontrado em s3://{bucket}/{prefix}"
        )

    latest = max(
        candidates,
        key=lambda item: item["LastModified"]
    )

    return latest



def download_latest_output(
    s3_client,
    bucket: str,
    prefix: str,
    output_format: str,
    output_dir: Path
) -> Path:

    latest = find_latest_output(
        s3_client,
        bucket,
        prefix
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    key = latest["Key"]

    local_path = output_dir / f"livros_processados.{output_format}"

    s3_client.download_file(
        bucket,
        key,
        str(local_path)
    )

    print(f"Arquivo encontrado: s3://{bucket}/{key}")
    print(f"Última modificação: {latest['LastModified']}")
    print(f"Download concluído: {local_path}")

    return local_path

