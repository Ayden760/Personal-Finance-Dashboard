from app.api.user_dependencies import UserServiceDependency
from app.core.dtos.user_registration_dto import UserRegistrationDto, UserResponseDto
from app.core.dtos.user_sign_in_dto import UserSignInDto, UserSignInResponseDto
from app.core.dtos.verify_email_request_dto import VerifyEmailRequestDto
from fastapi import APIRouter

router = APIRouter(prefix="/user", tags=["user"])


@router.post("/register", response_model=UserResponseDto, status_code=201)
def register(
    service: UserServiceDependency,
    data: UserRegistrationDto,
):
    user = service.register(data)
    return UserResponseDto.model_validate(user)


@router.post("/verify", status_code=200)
def verify(service: UserServiceDependency, data: VerifyEmailRequestDto) -> None:
    service.verify(data.token)


@router.post("/sign-in", response_model=UserSignInResponseDto, status_code=200)
def sing_in(
    service: UserServiceDependency, data: UserSignInDto
) -> UserSignInResponseDto:
    token = service.sign_in(data.username, data.password)
    return UserSignInResponseDto(access_token=token)
