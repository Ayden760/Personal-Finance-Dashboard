from pydantic import BaseModel


class UserSignInDto(BaseModel):
    username: str
    password: str


class UserSignInResponseDto(BaseModel):
    access_token: str
    token_type: str = "bearer"
