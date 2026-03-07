from backend.app.models import User

def test_create_user():
    User(
        username='test',
        email='test@test',
        password='secret'
    )
    assert user.username == 'test'

