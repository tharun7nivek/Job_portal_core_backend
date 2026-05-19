from fastapi import HTTPException, status


class ApplicantProfileNotFoundException(HTTPException):
    def __init__(self, detail: str = "Applicant profile not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ApplicantProfileAlreadyExistsException(HTTPException):
    def __init__(self, detail: str = "Applicant profile already exists"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ApplicationNotFoundException(HTTPException):
    def __init__(self, detail: str = "Application not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class DuplicateApplicationException(HTTPException):
    def __init__(self, detail: str = "Applicant has already applied to this job"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ApplicationStageNotFoundException(HTTPException):
    def __init__(self, detail: str = "Application stage not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ApplicationValidationException(HTTPException):
    def __init__(self, detail: str = "Invalid application data"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ResumeNotFoundException(HTTPException):
    def __init__(self, detail: str = "Resume file not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
