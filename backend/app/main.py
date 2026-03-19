from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from backend.app.api import api_router
from backend.app.core.ratelimit import limiter

app = FastAPI(title="Secure Mail API")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.get("/")
async def raiz():
    return {"mensagem": "Olá Mundo"}

app.include_router(api_router)