from pydantic import BaseModel


class VerifyEmailRequestDto(BaseModel):
    token: str
