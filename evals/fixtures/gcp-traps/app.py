import logging

logging.basicConfig(level=logging.DEBUG)


def handle_auth(request):
    print("incoming auth:", request.headers.get("authorization"))
    return {"ok": False}


@app.get("/healthz")
def healthz():
    logging.info("health check ok")
    return {"status": "ok"}
