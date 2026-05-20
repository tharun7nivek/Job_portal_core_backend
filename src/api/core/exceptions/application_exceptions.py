"""HTTP exceptions for applicant profiles and job applications."""

from fastapi import HTTPException, status


class ApplicantProfileNotFoundException(HTTPException):
    """Raised when an applicant profile cannot be found."""

    def __init__(self, detail: str = "Applicant profile not found"):
        """Create a 404 profile-not-found response."""
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ApplicantProfileAlreadyExistsException(HTTPException):
    """Raised when an applicant profile already exists for a user."""

    def __init__(self, detail: str = "Applicant profile already exists"):
        """Create a 400 duplicate-profile response."""
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ApplicationNotFoundException(HTTPException):
    """Raised when an application cannot be found."""

    def __init__(self, detail: str = "Application not found"):
        """Create a 404 application-not-found response."""
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class DuplicateApplicationException(HTTPException):
    """Raised when an applicant applies to the same job twice."""

    def __init__(self, detail: str = "Applicant has already applied to this job"):
        """Create a 400 duplicate-application response."""
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ApplicationStageNotFoundException(HTTPException):
    """Raised when an application stage cannot be found."""

    def __init__(self, detail: str = "Application stage not found"):
        """Create a 404 stage-not-found response."""
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ApplicationValidationException(HTTPException):
    """Raised when application data fails business validation."""

    def __init__(self, detail: str = "Invalid application data"):
        """Create a 400 application-validation response."""
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ResumeNotFoundException(HTTPException):
    """Raised when a stored resume file cannot be found."""

    def __init__(self, detail: str = "Resume file not found"):
        """Create a 404 resume-not-found response."""
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
