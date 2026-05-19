from fastapi import HTTPException, status


class InvalidCredentialsException(HTTPException):
    """Raised when user credentials are invalid."""
    def __init__(self, detail: str = "Invalid credentials"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class EmailAlreadyRegisteredException(HTTPException):
    """Raised when attempting to register with an email that already exists."""
    def __init__(self, detail: str = "Email already registered"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class PasswordValidationException(HTTPException):
    """Raised when password validation fails."""
    def __init__(self, detail: str = "Password validation failed"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class UnauthorizedException(HTTPException):
    """Raised when user is not authorized to perform an action."""
    def __init__(self, detail: str = "Not authorized"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )


class InvalidTokenException(HTTPException):
    """Raised when token validation fails."""
    def __init__(self, detail: str = "Could not validate credentials"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class JobNotFoundException(HTTPException):
    """Raised when a job is not found."""
    def __init__(self, job_id: int = None, detail: str = "Job not found"):
        if job_id:
            detail = f"Job with id {job_id} not found"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
        )


class JobValidationException(HTTPException):
    """Raised when job data validation fails."""
    def __init__(self, detail: str = "Invalid job data"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class JobAccessDeniedException(HTTPException):
    """Raised when user is not authorized to access/modify a job."""
    def __init__(self, detail: str = "Access denied to this job"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )
