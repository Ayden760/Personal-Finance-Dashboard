import unittest
from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.exceptions.token_exceptions import InvalidAccessTokenError
from app.core.security.access_token import create_access_token, decode_access_token
from app.core.security.email_verification import (
    create_verification_token,
    hash_verification_token,
)
from app.utils.password import hash_password, verify_password
from jose import jwt


class SecurityUtilsTests(unittest.TestCase):
    def test_password_hash_round_trip(self) -> None:
        hashed = hash_password("correct horse battery staple")

        self.assertNotEqual(hashed, "correct horse battery staple")
        self.assertTrue(verify_password("correct horse battery staple", hashed))
        self.assertFalse(verify_password("wrong password", hashed))

    def test_verification_token_is_hashed_consistently(self) -> None:
        raw_token, token_hash = create_verification_token()

        self.assertTrue(raw_token)
        self.assertEqual(token_hash, hash_verification_token(raw_token))
        self.assertNotEqual(raw_token, token_hash)

    def test_access_token_round_trip(self) -> None:
        token = create_access_token("42")

        self.assertEqual(decode_access_token(token), 42)

    def test_invalid_access_token_is_rejected(self) -> None:
        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token("not-a-valid-token")

    def test_expired_access_token_is_rejected(self) -> None:
        expired_token = jwt.encode(
            {
                "sub": "42",
                "exp": datetime.now(UTC) - timedelta(minutes=1),
            },
            settings.jwt_secret_key,
            algorithm="HS256",
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(expired_token)


if __name__ == "__main__":
    unittest.main()
