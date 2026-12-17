import boto3
from src.config import Settings

def create_session(settings: Settings) -> boto3.Session:
    # Boto3 usa a cadeia padrão de credenciais:
    # variáveis de ambiente, perfil AWS CLI, role etc.
    # No AWS Academy, as credenciais temporárias podem ser exportadas
    # no ambiente ou preenchidas no .env.
    return boto3.Session(region_name=settings.region)

def create_clients(settings: Settings):
    session = create_session(settings)
    return session.client("s3"), session.client("glue")
