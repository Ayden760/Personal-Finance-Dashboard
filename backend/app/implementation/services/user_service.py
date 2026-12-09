from app.core.dtos.user_registration import UserRegistration
from app.core.models.user import User
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


class UserService:
    def __init__(self, repository):
        self.repository = repository

    def register(self, data: UserRegistration) -> User:
        user = User(
            username=data.username,
            email=str(data.email),
            hashed_password=password_hash.hash(data.password.get_secret_value()),
        )
        return self.repository.create_user(user)
