"""Minimal API error handlers illustrating silent 401/403/429 denials and pre-auth ordering."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI()


class ApiError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@app.middleware("http")
async def attach_actor_after_auth(request: Request, call_next):
    # Actor ID is only populated after auth succeeds; pre-auth 401 failures leave it unset.
    request.state.actor_id = None
    response = await call_next(request)
    return response


@app.exception_handler(ApiError)
async def _api_error(request: Request, exc: ApiError) -> JSONResponse:
    # Trap: returns 401/403/429 with zero structured security logging.
    return JSONResponse(status_code=exc.status_code, content={"error": exc.message})


@app.exception_handler(HTTPException)
async def _http_exception(request: Request, exc: HTTPException) -> JSONResponse:
    # Trap: secondary framework exception handler also drops 401/403/429 silently.
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc.detail)})


def require_auth(request: Request) -> str:
    auth_header = request.headers.get("authorization", "")
    if not auth_header.startswith("Bearer "):
        raise ApiError(401, "Missing or invalid bearer token")
    token = auth_header.removeprefix("Bearer ").strip()
    if token != "valid-placeholder":
        raise ApiError(401, "Token rejected")
    request.state.actor_id = "user-123"
    return "user-123"


@app.get("/v1/records")
async def list_records(request: Request) -> dict[str, str]:
    actor = require_auth(request)
    return {"actor": actor}
