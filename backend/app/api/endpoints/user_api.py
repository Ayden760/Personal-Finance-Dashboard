from app.api.user_dependencies import UserServiceDependency
from app.core.dtos.user_registration import UserRegistration, UserResponse
from app.core.dtos.user_sign_in import UserSignIn, UserSignInResponse
from app.core.dtos.verify_email_request import VerifyEmailRequest
from fastapi import APIRouter

router = APIRouter(prefix="/user", tags=["user"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(
    service: UserServiceDependency,
    data: UserRegistration,
):
    user = service.register(data)
    return UserResponse.model_validate(user)


@router.post("/verify", status_code=200)
def verify(service: UserServiceDependency, data: VerifyEmailRequest) -> None:
    service.verify(data.token)


@router.post("/sign-in", response_model=UserSignInResponse, status_code=200)
def sing_in(service: UserServiceDependency, data: UserSignIn) -> UserSignInResponse:
    token = service.sign_in(data.username, data.password)
    return UserSignInResponse(access_token=token)
