from logging.config import fileConfig
import os
import sys
from os.path import split, realpath

from sqlalchemy import engine_from_config, pool
from alembic import context

# 1. Ajuste do Path: Garante que o Python encontre a pasta 'backend'
# Adiciona a raiz do projeto (/app) ao sys.path
sys.path.append(realpath(split(__file__)[0] + "/../"))

# 2. Imports do Banco e Modelos
# Importamos o Base e o modelo User para que o metadata seja preenchido
from backend.app.database.base import Base
from backend.app.models.user import User  # ESSENCIAL para o autogenerate ver a tabela 'users'

# Objeto de configuração do Alembic
config = context.config

# Configura o log se o arquivo .ini existir
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 3. Configuração Dinâmica da URL
# Sobrescreve a URL do sqlalchemy.url com a variável de ambiente do Docker
db_url = os.getenv("DATABASE_URL")
if db_url:
    config.set_main_option("sqlalchemy.url", db_url)

# Define o metadata que o Alembic usará para comparar o banco com o código
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Executa migrações no modo 'offline'."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """Executa migrações no modo 'online' (conectado ao banco)."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()