#!/bin/bash

set -e

export PYTHONPATH=$PYTHONPATH:/app

echo Esperando o banco de dados ficar pronto...

echo Rodando migrações do Alembic...
alembic upgrade head

echo Iniciando o servidor FastAPI...
exec uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
