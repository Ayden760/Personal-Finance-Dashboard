from pydantic import BaseModel, EmailStr, SecretStr


class UserRegistration(BaseModel):
    username: str
    email: EmailStr
    password: SecretStr


class UserResponse(BaseModel):
    username: str
    email: EmailStr

    model_config = {"from_attributes": True}
