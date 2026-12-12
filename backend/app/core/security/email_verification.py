from hashlib import sha256
from secrets import token_urlsafe


def create_verification_token() -> tuple[str, str]:
    token = token_urlsafe(32)
    token_hash = sha256(token.encode()).hexdigest()
    return token, token_hash


def hash_verification_token(token: str) -> str:
    return sha256(token.encode()).hexdigest()
