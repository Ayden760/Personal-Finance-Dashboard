from pydantic import BaseModel, EmailStr, SecretStr


class UserRegistrationDto(BaseModel):
    username: str
    email: EmailStr
    password: SecretStr


class UserResponseDto(BaseModel):
    username: str
    email: EmailStr

    model_config = {"from_attributes": True}
