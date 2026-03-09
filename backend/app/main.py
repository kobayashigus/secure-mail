from fastapi import FastAPI
from backend.app.api.routes import health
from backend.app.api.routes import users

app = FastAPI()

@app.get("/")
async def raiz():
    return {"mensagem": "Olá Mundo"}

app.include_router(users.router)
app.include_router(health.router)
