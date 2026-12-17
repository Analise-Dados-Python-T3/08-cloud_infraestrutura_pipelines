import time

TERMINAL_STATES = {"SUCCEEDED", "FAILED", "STOPPED", "TIMEOUT"}

def start_job(glue_client, job_name: str) -> str:
    response = glue_client.start_job_run(JobName=job_name)
    run_id = response["JobRunId"]
    print(f"Glue Job iniciado: {job_name}")
    print(f"JobRunId: {run_id}")
    return run_id

def wait_for_job(glue_client, job_name: str, run_id: str,
                 poll_interval: int = 15) -> dict:
    while True:
        response = glue_client.get_job_run(
            JobName=job_name,
            RunId=run_id,
            PredecessorsIncluded=False
        )
        run = response["JobRun"]
        state = run["JobRunState"]
        print(f"Status do Glue Job: {state}")

        if state in TERMINAL_STATES:
            if state != "SUCCEEDED":
                error = run.get("ErrorMessage", "Sem mensagem de erro retornada.")
                raise RuntimeError(f"Glue Job terminou com status {state}: {error}")
            return run

        time.sleep(poll_interval)
