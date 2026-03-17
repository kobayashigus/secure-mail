from fastapi import FastAPI
from backend.app.api import api_router

app = FastAPI(title="Secure Mail API")

@app.get("/")
async def raiz():
    return {"mensagem": "Olá Mundo"}

app.include_router(api_router)
