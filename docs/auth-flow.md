# Fluxo de Autenticação - SecureMail API

Este documento detalha o ciclo de vida da autenticação, integrando segurança em camadas com **FastAPI**, **PostgreSQL (Sessões)** e **Redis (Proteção de Borda)**.

---

## 1. Processo de Login e Defesa Ativa
O sistema utiliza uma estratégia de "fail-fast" para proteger as contas de usuários contra acessos indevidos.

1.  **Proteção Anti-Brute Force (Redis):**
    * Antes de consultar o banco de dados, a API verifica no Redis o contador `login_retries:{email}`.
    * **Bloqueio:** Após **5 tentativas falhas**, o acesso é bloqueado temporariamente por **10 minutos** (600s).
2.  **Validação de Credenciais:**
    * A senha é comparada via **Argon2** (através do `verify_password`).
    * Em caso de falha, o contador no Redis é incrementado e o evento é registrado no `logger.warning` com IP e User-Agent.
3.  **Criação de Sessão Persistente:**
    * Após o sucesso, o contador de erros no Redis é deletado.
    * Gera-se um par de tokens (Access e Refresh) via JWT.
    * A sessão é registrada na tabela `user_sessions` (detalhada no item 4).

## 2. Emissão e Armazenamento de Tokens
Os tokens são entregues exclusivamente via **Cookies HttpOnly**, mitigando riscos de ataques XSS.

* **`access_token`:** Expiração curta (configurada no `.env`), usado para autorizar requisições.
* **`refresh_token`:** Expiração longa (7 dias), usado exclusivamente para renovar o acesso.
* **Flags de Segurança:**
    * `HttpOnly`: Impede acesso via JavaScript.
    * `SameSite=Lax`: Proteção contra ataques CSRF.
    * `Secure=True`: Garante envio apenas via túneis HTTPS.

## 3. Rotação de Tokens (Refresh Flow)
O sistema implementa **Refresh Token Rotation**, garantindo que cada `refresh_token` seja usado apenas uma vez.

1.  **Validação de Hash:** O sistema não armazena o token em texto limpo. Ele gera um hash **SHA-256** do token recebido e busca a correspondência no banco.
2.  **Ciclo de Renovação:**
    * A sessão antiga é marcada como `is_active = False` e recebe um timestamp em `revoked_at`.
    * Um **novo par** (Access + Refresh) é gerado.
    * Uma **nova linha** de sessão é inserida no banco de dados para o novo ciclo.
3.  **Detecção de Reuso:** Se um token já desativado ou inexistente for apresentado, a API nega o acesso imediatamente, prevenindo ataques de replicação de sessão.



## 4. Gestão de Sessões e Fingerprinting
Diferente de autenticações JWT puras, esta API mantém controle granular sobre cada dispositivo logado.

* **Vínculo de Contexto:** Cada registro em `user_sessions` armazena o **IP Address** e o **User-Agent** do dispositivo no momento do login/refresh.
* **Persistência:** O uso do PostgreSQL permite que o administrador (ou o usuário) revogue sessões específicas remotamente.
* **Trilha de Auditoria:** Logs registram sucessos e falhas, permitindo identificar padrões de ataque em tempo real.

## 5. Logout e Invalidação
1.  **Lado Servidor:** O endpoint `/logout` localiza o hash do token atual e define `is_active = False`, invalidando permanentemente aquele refresh token no banco.
2.  **Lado Cliente:** A API responde com o comando `delete_cookie` para remover os rastros de autenticação do navegador.

---

### Resumo Técnico de Features Implementadas

| Componente | Tecnologia | Finalidade |
| :--- | :--- | :--- |
| **Hashing de Senha** | Argon2 | Proteção contra ataques de dicionário e GPU. |
| **Rate Limit** | Redis (SlowAPI) | Prevenção de DoS e Brute Force. |
| **Integridade de Token** | SHA-256 | Proteção do banco contra vazamento de tokens ativos. |
| **Sessões** | SQLAlchemy (Postgres) | Controle de estado e revogação de dispositivos. |
| **Log de Auditoria** | Python Logging | Rastreabilidade de eventos críticos de segurança. |