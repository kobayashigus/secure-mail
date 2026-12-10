# SecureMail

Servidor de e-mail self-hosted com foco em segurança. Este repositório contém a **API de autenticação** em FastAPI — registro, login, sessões em PostgreSQL e proteção de borda com Redis — construída como estudo aplicado de hardening e autenticação segura.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.11x-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

## Status

| Camada | Status |
| :--- | :--- |
| Registro de usuário com validação de senha | ✅ Implementado |
| Login com JWT (access + refresh) | ✅ Implementado |
| Sessões em PostgreSQL + rotação de refresh token | ✅ Implementado |
| Rate limiting com Redis (SlowAPI) | ✅ Implementado |
| Logging de requisições (IP, user-agent, status, latência) | ✅ Implementado |
| Servidor de e-mail (Postfix/Dovecot), SPF/DKIM/DMARC | 🚧 Planejado |
| Envio SMTP / leitura IMAP na API | 🚧 Planejado |
| Frontend React | 🚧 Planejado |
| 2FA (TOTP), PGP, antispam, Fail2Ban, CSRF | 🚧 Planejado |

> O roadmap de 30 dias está no fim deste documento. As camadas de e-mail e frontend ainda não existem no código.

## Arquitetura

```mermaid
flowchart LR
    C[Cliente / Frontend] -->|HTTP :8000| API[FastAPI]
    API -->|SQLAlchemy| PG[(PostgreSQL 15)]
    API -->|rate limit| RD[(Redis 7)]
    MT[Postfix / Dovecot<br/>planejado] -.-> API
```

Apenas a porta `8000` é exposta ao host. PostgreSQL e Redis ficam em rede interna do Docker, sem mapeamento de portas — ver [SD-006](docs/security-decisions.md).

## Stack

| Componente | Tecnologia |
| :--- | :--- |
| API | FastAPI + Uvicorn |
| ORM / migrações | SQLAlchemy + Alembic |
| Banco | PostgreSQL 15 |
| Cache / rate limit | Redis 7 + SlowAPI |
| Hash de senha | Argon2id (Passlib) |
| Tokens | JWT HS256 (python-jose) |
| Infra local | Docker + Docker Compose |

## Segurança implementada

| Controle | Implementação |
| :--- | :--- |
| Hash de senha | Argon2id (`m=65536, t=3, p=4`) |
| Política de senha | Mínimo 8 caracteres, maiúscula, minúscula, número e símbolo |
| Access token | JWT de curta duração em cookie `HttpOnly`, `Secure`, `SameSite=Lax` |
| Refresh token | Rotação obrigatória; apenas o hash SHA-256 é persistido |
| Detecção de reuso | Token rotacionado reapresentado revoga todas as sessões do usuário |
| Rate limiting | 7 requisições/minuto no login, por IP, via Redis |
| Auditoria | Log estruturado com IP, método, rota, status e user-agent |
| Isolamento | Banco e cache sem portas publicadas no host |

Detalhes em [docs/auth-flow.md](docs/auth-flow.md) e [docs/security-decisions.md](docs/security-decisions.md).

## Endpoints

| Método | Rota | Descrição | Auth |
| :--- | :--- | :--- | :--- |
| GET | `/` | Retorno trivial da API | Não |
| GET | `/health/` | Status da API + conexão com o banco | Não |
| POST | `/users/` | Cria usuário (valida e-mail, username único e complexidade da senha) | Não |
| GET | `/users/` | Lista usuários | Não ⚠️ |
| POST | `/login/` | Autentica e define os cookies de access/refresh | Não |
| POST | `/login/logout` | Revoga a sessão e limpa os cookies | Cookie |
| POST | `/auth/refresh` | Rotaciona access e refresh tokens | Cookie |
| GET | `/protected/` | Retorna o usuário autenticado | Access token |

Documentação interativa (Swagger): `http://localhost:8000/docs`.

## Como rodar

Pré-requisitos: Docker e Docker Compose.

```bash
git clone <url-do-repositorio>
cd secure-mail-main

cp .env.example .env
# edite o .env (veja a tabela abaixo)

docker compose up --build
```

As migrações do Alembic rodam automaticamente na inicialização, via `scripts/entrypoint.sh`. A API fica em `http://localhost:8000`.

Gerar uma `SECRET_KEY` forte:

```bash
openssl rand -hex 32
```

### Variáveis de ambiente

| Variável | Exemplo | Descrição |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `development` | Ambiente de execução |
| `DATABASE_URL` | `postgresql://user:pass@postgres:5432/securemail` | Conexão usada pelo SQLAlchemy/Alembic |
| `POSTGRES_USER` | `securemail` | Usuário do container PostgreSQL |
| `POSTGRES_PASSWORD` | `...` | Senha do PostgreSQL |
| `POSTGRES_DB` | `securemail` | Nome do banco |
| `SECRET_KEY` | `openssl rand -hex 32` | Chave de assinatura dos JWT |
| `ALGORITHM` | `HS256` | Algoritmo de assinatura |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Validade do access token |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Validade do refresh token |
| `REDIS_URL` | `redis://redis:6379` | Conexão do Redis / rate limiter |

## Estrutura do projeto

```text
.
├── alembic/                  # Migrações (users, user_sessions)
├── backend/app/
│   ├── api/routes/           # health, users, login, auth, protected
│   ├── core/                 # config, security, ratelimit, logger, health
│   ├── database/             # engine, sessão e Base
│   ├── dependencies/         # get_db, get_redis, get_current_user
│   ├── models/               # User, UserSession
│   ├── schemas/              # validação Pydantic
│   └── services/             # AuthService (login, refresh, logout)
├── docs/                     # auth-flow.md, security-decisions.md
├── frontend/                 # (planejado)
├── infrastructure/           # (planejado: Postfix, Dovecot, OpenDKIM)
├── scripts/entrypoint.sh     # migra + sobe o Uvicorn
└── tests/                    # testes
```

## Testes

Ainda não há suíte automatizada com `pytest`. O arquivo `tests/test_db.py` é um script manual que cria um usuário de teste e valida a geração de UUID:

```bash
python -m tests.test_db
```

## Limitações conhecidas

- **Cookies `Secure` em HTTP local:** os cookies são marcados como `Secure`, então o navegador os descarta em `http://localhost`. Para testar o fluxo de login localmente é preciso HTTPS (ou ajustar o flag em desenvolvimento).
- **`GET /users/` público:** o endpoint lista todos os usuários sem autenticação e provavelmente não deveria estar exposto.
- **Redis sem healthcheck:** o `docker-compose.yml` aguarda apenas o PostgreSQL; a API pode subir antes do Redis.
- **Health check parcial:** `/health/` verifica só o banco, não o Redis.
- **Camadas incompletas:** `frontend/` e `infrastructure/` estão vazias; SMTP/IMAP ainda não foram implementados.

## Roadmap de 30 dias

**Autenticação e base**
- [x] Dia 1 — Estrutura do projeto, repositório e README inicial
- [x] Dia 2 — FastAPI, endpoint `/health`, ambiente Docker
- [x] Dia 3 — PostgreSQL, model `User`, migrations com Alembic
- [x] Dia 4 — Registro, hash Argon2, validação de entrada
- [x] Dia 5 — Login, JWT access + refresh, dependência de autenticação
- [x] Dia 6 — Rate limiting, bloqueio de tentativas, log de login (IP + user-agent)
- [x] Dia 7 — Documentação: `auth-flow.md` e `security-decisions.md`

**Servidor de e-mail**
- [ ] Dia 8 — VPS Ubuntu com Postfix e Dovecot
- [ ] Dia 9 — TLS com Let's Encrypt e conexão segura obrigatória
- [ ] Dia 10 — SPF no DNS e teste de envio
- [ ] Dia 11 — OpenDKIM e assinatura de mensagens
- [ ] Dia 12 — DMARC e teste no mail-tester
- [ ] Dia 13 — Integração SMTP e endpoint `/send-email`
- [ ] Dia 14 — Leitura via IMAP e endpoint `/emails`

**Frontend**
- [ ] Dia 15 — React e tela de login
- [ ] Dia 16 — Tela de registro integrada à API
- [ ] Dia 17 — Inbox e listagem de e-mails
- [ ] Dia 18 — Visualização de e-mail com sanitização de HTML (XSS)
- [ ] Dia 19 — Modal de envio com upload de anexos
- [ ] Dia 20 — Pastas (Inbox, Sent, Trash)
- [ ] Dia 21 — Melhorias de UX e tratamento seguro de erros

**Segurança avançada**
- [ ] Dia 22 — 2FA (TOTP) com QR code
- [ ] Dia 23 — Auditoria de logins, envios e alterações de senha
- [ ] Dia 24 — Proteção CSRF e security headers
- [ ] Dia 25 — Filtro antispam básico e limite de envio por usuário
- [ ] Dia 26 — Criptografia opcional PGP (GnuPG)
- [ ] Dia 27 — Fail2Ban e hardening do servidor
- [ ] Dia 28 — Threat model e mapa de ataques mitigados
- [ ] Dia 29 — Testes de segurança (SQL injection, XSS, brute force, header injection)
- [ ] Dia 30 — Documentação final (arquitetura, checklist, roadmap futuro) e vídeo demo

## Licença

[MIT](LICENSE) © 2026 Gustavo Kobayashi

---

Projeto de estudo. Não é afiliado a nenhum provedor de e-mail e não deve ser usado em produção sem auditoria independente.
