class InvalidVerificationTokenError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class EmailNotVerifiedError(Exception):
    pass


class UserAlreadyExistsError(Exception):
    pass
