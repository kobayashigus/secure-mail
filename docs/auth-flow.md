#  Fluxo de Autenticação - SecureMail API

Este documento detalha o ciclo de vida da autenticação de usuários, integrando **JWT**, **HttpOnly Cookies** e **Gerenciamento de Sessões** via PostgreSQL e Redis.

---

## 1. Processo de Login e Criação de Sessão
1. **Entrada de Dados:** O usuário envia as credenciais `email` e `password`.
2. **Sanitização e Segurança:**
    * A API valida o formato dos dados via **Pydantic Schemas**.
    * O **Rate Limit** (Redis) verifica se o IP excedeu o limite de requisições.
    * O **Redis** verifica se o e-mail está em bloqueio temporário por múltiplas falhas de senha.
3. **Autenticação:** A senha é comparada com o hash (**Argon2**) armazenado no PostgreSQL.
4. **Persistência da Sessão:**
    * A API gera um par de tokens: **Access Token** (curto) e **Refresh Token** (longo).
    * Um registro é criado na tabela `user_sessions` contendo: `user_id`, o hash do `refresh_token`, o `user-agent` e a data de expiração.
5. **Finalização:** Logs registram o sucesso e o contador de tentativas no Redis é resetado.

## 2. Emissão e Armazenamento de Tokens
Os tokens são entregues exclusivamente via **Cookies HttpOnly** para mitigar riscos de XSS:
1. **`access_token`:** Armazenado em cookie com expiração curta (ex: 15 min).
2. **`refresh_token`:** Armazenado em cookie com expiração longa (ex: 7 a 30 dias), vinculado à sessão no banco.
3. **Flags de Segurança:**
    * `HttpOnly`: Impede acesso via JavaScript.
    * `SameSite=Lax`: Proteção contra ataques CSRF.
    * `Secure`: Garante envio apenas via HTTPS.

## 3. Rotação de Tokens (Refresh Flow)
Quando o `access_token` expira, o sistema mantém a sessão ativa sem novo login manual:
1. O cliente consome o endpoint `/refresh` enviando o cookie do `refresh_token`.
2. A API valida a assinatura do token e busca o hash correspondente na tabela `user_sessions`.
3. **Estratégia de Rotação:**
    * O registro da sessão antiga é deletado ou invalidado no banco.
    * Um **novo par** de tokens (Access + Refresh) é gerado.
    * Um novo registro de sessão é inserido no banco para o próximo ciclo.
4. **Proteção de Reuso:** Se um `refresh_token` antigo/já usado for apresentado, a API detecta uma possível intrusão e revoga todas as sessões do usuário.

## 4. Acesso a Rotas Protegidas
1. O navegador envia automaticamente o cookie `access_token` em cada requisição privada.
2. A dependência `get_current_user` extrai e valida o token (assinatura e expiração).
3. **Vínculo de Contexto:** A API pode comparar o `user-agent` da requisição com o armazenado na sessão para garantir que o dispositivo não mudou abruptamente.
4. O `user_id` é extraído do payload para buscar o objeto do usuário e injetá-lo na rota.

## 5. Logout e Revogação
1. **Invalidação no Servidor:** O endpoint `/logout` deleta permanentemente o registro da sessão na tabela `user_sessions`, invalidando o `refresh_token`.
3. **Limpeza no Cliente:** A API responde com o comando `delete_cookie` para remover os tokens do navegador.