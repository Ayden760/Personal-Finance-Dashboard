from pydantic import BaseModel


class UserSignIn(BaseModel):
    username: str
    password: str


class UserSignInResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
