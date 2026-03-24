# Security Decisions Record (SDR) - Secure Mail API

Este documento registra as decisões de design de segurança, justificando as escolhas técnicas e as mitigações aplicadas.

---

## SD-001: Hashing de Senhas (Argon2id)
* **Decisão:** Utilização do algoritmo **Argon2id**.
* **Contexto:** Senhas não podem ser armazenadas em texto puro e precisam de resistência a ataques de hardware moderno.
* **Mitigação:** Proteção superior contra ataques de força bruta e Side-Channel em comparação ao Bcrypt/PBKDF2.

## SD-002: Gestão de Sessões e Refresh Token Rotation
* **Decisão:** Implementação de JWT com rotação obrigatória de Refresh Tokens persistida em banco de dados.
* **Contexto:** Garantir que um token de longa duração interceptado tenha utilidade limitada.
* **Mitigação:** Detecta tentativas de reuso e permite a revogação global de sessões do usuário em caso de comprometimento.

## SD-003: Validação de Fingerprint (Contextual Auth)
* **Decisão:** Comparação do **User-Agent** em todas as validações de token e fluxos de renovação.
* **Contexto:** Impedir que cookies interceptados sejam utilizados em dispositivos ou navegadores diferentes do original.
* **Mitigação:** Mitigação ativa de **Session Hijacking**.

## SD-004: Armazenamento Seguro de Tokens
* **Decisão:** Uso de cookies com as flags **HttpOnly**, **Secure** e **SameSite=Lax**.
* **Contexto:** Evitar roubo de tokens via scripts maliciosos (XSS) e mitigar ataques CSRF.
* **Mitigação:** Garante que o token nunca seja acessível via JavaScript no Frontend.

## SD-005: Defesa de Borda e Rate Limiting
* **Decisão:** Uso do **Redis** para controle de taxa de requisições e bloqueio de IPs suspeitos.
* **Contexto:** Prevenir abuso nos endpoints de login, registro e envio.
* **Mitigação:** Proteção contra DoS e ataques automatizados de "Credential Stuffing".

## SD-006: Isolamento de Infraestrutura (Hardening)
* **Decisão:** Segregação de serviços via redes internas Docker e remoção de mapeamento de portas externas para PostgreSQL e Redis.
* **Contexto:** Reduzir a superfície de ataque lateral do servidor.
* **Mitigação:** Apenas a porta da API (8000) é exposta; o banco de dados é invisível para a rede externa.

## SD-007: Observabilidade e Auditoria Diferenciada
* **Decisão:** Implementação de logs de segurança com níveis de severidade (INFO, WARNING, CRITICAL).
* **Contexto:** Necessidade de identificar tentativas de invasão em tempo real.
* **Mitigação:** Facilita a análise forense e permite a integração futura com ferramentas de IPS/IDS (Intrusion Detection Systems).