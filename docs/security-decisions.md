# Security Decisions Record (SDR) - Secure Mail API

Este documento registra as decisões de design de segurança tomadas durante o desenvolvimento do projeto, justificando as escolhas técnicas e as mitigações aplicadas.

---

## 01. Gestão de Credenciais e Hashing
* **Decisão:** Utilização do algoritmo **Argon2** para o hashing de senhas.
* **Contexto:** Senhas não podem ser armazenadas em texto puro. O Argon2 foi escolhido por ser resistente a ataques de GPU e サイドチャネル (side-channel).
* **Mitigação:** Proteção contra ataques de dicionário e força bruta em caso de vazamento da tabela `users`.

## 02. Autenticação e Sessão
* **Decisão:** Implementação de **JWT (JSON Web Tokens)** com fluxo de **Access** e **Refresh Tokens**.
* **Contexto:** Necessidade de uma API stateless. O Access Token tem expiração curta, enquanto o Refresh Token permite renovação segura.
* **Mitigação:** Minimiza o impacto de um token interceptado (Short-lived tokens).

## 03. Controle de Taxa (Rate Limiting)
* **Decisão:** Uso da biblioteca `slowapi` integrada ao **Redis**.
* **Contexto:** Prevenir abuso nos endpoints de login, registro e, futuramente, envio de e-mails.
* **Mitigação:** Proteção contra DoS (Denial of Service) e Brute Force estruturado.

## 04. Observabilidade e Auditoria
* **Decisão:** Middleware customizado para logging detalhado de requisições HTTP.
* **Contexto:** Captura de IP, User-Agent, Path e Status Code. Logs de erro (>=400) são priorizados.
* **Mitigação:** Facilita a análise forense e detecção de padrões de ataque (ex: varredura de endpoints inexistentes).

## 05. Isolamento de Infraestrutura (Docker)
* **Decisão:** Segregação de serviços via Docker Compose e uso de volumes para persistência.
* **Contexto:** O banco de dados PostgreSQL e o Redis rodam em containers isolados.
* **Mitigação:** Redução da superfície de ataque. 

## 06. Configuração de DNS e Reputação (Planejado)
* **Decisão:** Implementação estrita de **SPF, DKIM e DMARC**.
* **Contexto:** Garantir a entrega de e-mails e evitar que o servidor seja usado para Spoofing.
* **Mitigação:** Proteção de identidade de marca e combate ao Phishing.

## 07. Criptografia de Ponta-a-Ponta (Planejado)
* **Decisão:** Suporte opcional a **OpenPGP** (GnuPG).
* **Contexto:** Garantir privacidade total onde nem o administrador do servidor possa ler o conteúdo das mensagens.
* **Mitigação:** Proteção contra interceptação de dados e acesso não autorizado ao banco de dados.