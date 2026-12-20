import os
import structlog

log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logger = structlog.get_logger()


def handle_auth(request_id: str, client_ip: str):
    logger.warning(
        "auth.failed",
        request_id=request_id,
        source_ip=client_ip,
        outcome="denied",
        reason="invalid_credentials",
    )
    return {"ok": False}


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
