# email
Projeto de email com ferramentas de seguranca

📅 Roadmap de 30 Dias

✅ Dia 1

Criar estrutura do projeto

Subir repositório no GitHub

Criar README inicial

✅ Dia 2

Instalar FastAPI

Criar endpoint /health

Configurar ambiente com Docker

✅ Dia 3

Configurar PostgreSQL

Criar model User

Criar migrations (Alembic)

✅ Dia 4

Implementar registro

Hash de senha com Argon2 ou bcrypt

Validação de entrada

✅ Dia 5

Implementar login

JWT access + refresh token

Middleware de autenticação

✅ Dia 6

Rate limiting

Bloqueio após múltiplas tentativas

Logging de login (IP + user-agent)

✅ Dia 7

Criar documentação:

auth-flow.md

security-decisions.md


✅ Dia 8

Subir VPS Ubuntu

Instalar:

Postfix

Dovecot

✅ Dia 9

Configurar TLS (Let's Encrypt)

Forçar conexão segura

✅ Dia 10

Configurar SPF no DNS

Testar envio

✅ Dia 11

Instalar OpenDKIM

Configurar DKIM

Testar assinatura

✅ Dia 12

Configurar DMARC

Testar no mail-tester

✅ Dia 13

Integrar FastAPI com SMTP

Criar endpoint /send-email

✅ Dia 14

Integrar leitura via IMAP

Criar endpoint /emails

✅ Dia 15

Criar frontend React

Tela de login

✅ Dia 16

Tela de registro

Conectar com API

✅ Dia 17

Tela Inbox

Listagem de e-mails

✅ Dia 18

Tela de visualização de e-mail

Sanitização de HTML (proteção XSS)

✅ Dia 19

Modal de envio

Upload de anexos

✅ Dia 20

Sistema de pastas (Inbox, Sent, Trash)

✅ Dia 21

Melhorar UX

Tratar erros de forma segura

✅ Dia 22

Implementar 2FA (TOTP)

QR code para ativação

✅ Dia 23

Auditoria:

Logins

Envios

Alterações de senha

✅ Dia 24

Implementar proteção CSRF

Security headers

✅ Dia 25

Filtro anti-spam básico

Limite de envio por usuário

✅ Dia 26

Implementar criptografia opcional PGP usando:

GNU Privacy Guard

✅ Dia 27

Fail2Ban

Hardening do servidor

✅ Dia 28

Criar threat model

Mapear ataques mitigados

✅ Dia 29

Testes de segurança:

SQL injection

XSS

Brute force

Header injection

✅ Dia 30

Organizar documentação final:

Arquitetura

Checklist de segurança

Roadmap futuro

Gravar vídeo demo 
