from app.api.user_dependencies import UserServiceDependency
from app.core.dtos.user_registration_dto import UserRegistrationDto, UserResponseDto
from fastapi import APIRouter

router = APIRouter(prefix="/transaction", tags=["transaction"])


@router.get("/register", response_model=UserResponseDto, status_code=201)
def register(
    service: UserServiceDependency,
    data: UserRegistrationDto,
):
    user = service.register(data)
    return UserResponseDto.model_validate(user)
