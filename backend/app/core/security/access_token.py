from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.exceptions.token_exceptions import InvalidAccessTokenError
from jose import JWTError, jwt


def create_access_token(subject: str) -> str:
    expires_at = datetime.now(UTC) + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload = {
        "sub": subject,
        "exp": expires_at,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm="HS256",
    )


def decode_access_token(token: str) -> int:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=["HS256"],
        )
        expires_at = datetime.fromtimestamp(payload["exp"], tz=UTC)
        if expires_at < datetime.now(UTC):
            raise InvalidAccessTokenError()

        return int(payload["sub"])
    except (JWTError, KeyError, ValueError) as exc:
        raise InvalidAccessTokenError() from exc
