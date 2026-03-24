import time
from fastapi import FastAPI, Request
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api import api_router
from backend.app.core.ratelimit import limiter
from backend.app.core.logger import logger

app = FastAPI(title="Secure Mail API")

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.get("/")
async def raiz():
    return {"mensagem": "Olá Mundo"}

app.include_router(api_router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    ip = request.client.host
    user_agent = request.headers.get("user-agent", "Unknown")
    method = request.method
    url = request.url.path

    response = await call_next(request)

    process_time = (time.time() - start_time) * 1000
    status_code = response.status_code

    log_msg = f"IP: {ip} | Method: {method} | Path: {url} | Status: {status_code} | Time: {process_time:.2f}ms | UA: {user_agent}"

    if status_code >= 400:
        logger.error(log_msg)
    else:
        logger.info(log_msg)

    return response