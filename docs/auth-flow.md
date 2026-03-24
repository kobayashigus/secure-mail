# Fluxo de Autenticação - SecureMail API

Este documento detalha o ciclo de vida da autenticação, integrando segurança em camadas com FastAPI, PostgreSQL (Sessões) e Redis (Proteção de Borda).

## 1. Entrada de Credenciais e Proteção de Borda
* **Algoritmo de Hashing:** Argon2id (Parâmetros: m=65536, t=3, p=4).
* **Rate Limiting (Redis):** Implementado via `slowapi`. O bloqueio ocorre por IP e por identificador de conta (e-mail) para prevenir ataques de força bruta distribuídos.

## 2. Emissão de Tokens (JWT)
O sistema utiliza **HS256** para assinatura dos tokens, com as seguintes proteções:
* **Access Token:** Expiração de 15 minutos. Armazenado em Cookie `HttpOnly`, `Secure` e `SameSite=Lax`.
* **Refresh Token:** Expiração de 7 dias. Implementa **Refresh Token Rotation**.
* **Database-Backed:** O hash (SHA-256) do Refresh Token é persistido no PostgreSQL vinculado a uma `session_id`.

## 3. Validação de Fingerprint (Detecção de Anomalias) (Planejado)
Durante cada tentativa de `/refresh`, a API compara o contexto atual com o contexto de criação da sessão:
1.  **User-Agent Match:** Se houver mudança estrutural no navegador ou sistema operacional, a sessão é marcada como suspeita e invalidada.
2.  **IP Consistency:** Mudanças bruscas de IP (ex: mudança de país em 5 minutos) disparam um log de alerta e podem exigir re-autenticação (2FA planejado).

## 4. Rotação e Detecção de Reuso
Caso um `refresh_token` antigo seja apresentado (indicando que um atacante obteve um token já rotacionado):
* O sistema **revoga imediatamente todas as sessões ativas** daquele `user_id`.
* O status da sessão é alterado para `compromised`.

## 5. Logout e Revogação Remota
* **Logout Local:** Limpeza de cookies e invalidação do hash no banco.
* **Revogação Global:** O usuário pode "Sair de todos os dispositivos", o que invalida todos os hashes de token vinculados ao seu ID no PostgreSQL.

---

### Resumo Técnico de Features Implementadas

| Componente | Tecnologia | Finalidade |
| :--- | :--- | :--- |
| **Hashing de Senha** | Argon2 | Proteção contra ataques de dicionário e GPU. |
| **Rate Limit** | Redis (SlowAPI) | Prevenção de DoS e Brute Force. |
| **Integridade de Token** | SHA-256 | Proteção do banco contra vazamento de tokens ativos. |
| **Sessões** | SQLAlchemy (Postgres) | Controle de estado e revogação de dispositivos. |
| **Log de Auditoria** | Python Logging | Rastreabilidade de eventos críticos de segurança. |