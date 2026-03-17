import uuid
from backend.app.database.session import SessionLocal
from backend.app.models.user import User

db = SessionLocal()
try:
    # Criando um usuário de teste
    user = User(
        username="teste_uuid",
        email="uuid@teste.com",
        password="segredo"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    print(f"Usuário criado com sucesso!")
    print(f"ID gerado (UUID): {user.id}")
    print(f"Tipo do ID: {type(user.id)}")

    # Validação lógica
    if isinstance(user.id, uuid.UUID):
        print("Validação concluída: O ID é um objeto UUID legítimo.")
except Exception as e:
    print(f"Erro: {e}")
finally:
    db.close()