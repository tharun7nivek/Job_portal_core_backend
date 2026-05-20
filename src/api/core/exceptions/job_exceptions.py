"""HTTP exceptions shared by job and authentication flows."""

from fastapi import HTTPException, status


class InvalidCredentialsException(HTTPException):
    """Raised when user credentials are invalid."""

    def __init__(self, detail: str = "Invalid credentials"):
        """Create a 401 invalid-credentials response."""
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class EmailAlreadyRegisteredException(HTTPException):
    """Raised when attempting to register with an email that already exists."""

    def __init__(self, detail: str = "Email already registered"):
        """Create a 400 duplicate-email response."""
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class PasswordValidationException(HTTPException):
    """Raised when password validation fails."""

    def __init__(self, detail: str = "Password validation failed"):
        """Create a 400 password-validation response."""
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class UnauthorizedException(HTTPException):
    """Raised when user is not authorized to perform an action."""

    def __init__(self, detail: str = "Not authorized"):
        """Create a 403 unauthorized response."""
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )


class InvalidTokenException(HTTPException):
    """Raised when token validation fails."""

    def __init__(self, detail: str = "Could not validate credentials"):
        """Create a 401 invalid-token response."""
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class JobNotFoundException(HTTPException):
    """Raised when a job is not found."""

    def __init__(self, job_id: int = None, detail: str = "Job not found"):
        """Create a 404 job-not-found response."""
        if job_id:
            detail = f"Job with id {job_id} not found"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
        )


class JobValidationException(HTTPException):
    """Raised when job data validation fails."""

    def __init__(self, detail: str = "Invalid job data"):
        """Create a 400 job-validation response."""
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class JobAccessDeniedException(HTTPException):
    """Raised when user is not authorized to access/modify a job."""

    def __init__(self, detail: str = "Access denied to this job"):
        """Create a 403 job-access-denied response."""
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )
