"""Applicant profile routes.

Endpoints for applicants to manage their profile and for admins to
retrieve applicant profiles. Business logic is delegated to
`ApplicantService`.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.core.services.applicant_service import ApplicantService
from src.api.rest.routes.dependencies import get_db_dependency
from src.api.schemas.applicant_schema import applicant_schema
from src.api.utils.auth_verification import get_current_admin_user, get_current_user

router = APIRouter(tags=["applicants"])


@router.get("/applicant/profile", response_model=applicant_schema.ApplicantProfileResponse)
async def get_my_profile(
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Return the current applicant's profile.

    Requires authentication and that the user is an applicant.
    """
    service = ApplicantService(db)
    return await service.get_my_profile_service(current_user)


@router.post("/applicant/profile", response_model=applicant_schema.ApplicantProfileResponse)
async def create_my_profile(
    profile: applicant_schema.ApplicantProfileCreate,
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Create the current applicant's profile."""
    service = ApplicantService(db)
    return await service.create_my_profile_service(profile, current_user)


@router.post("/applicant/profile/update", response_model=applicant_schema.ApplicantProfileResponse)
async def update_my_profile(
    profile: applicant_schema.ApplicantProfileUpdate,
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Update the current applicant's profile."""
    service = ApplicantService(db)
    return await service.update_my_profile_service(profile, current_user)


@router.get(
    "/admin/applicants/{applicant_user_id}",
    response_model=applicant_schema.ApplicantProfileAdmin,
)
async def get_applicant_profile_admin(
    applicant_user_id: int,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Admin-only: retrieve an applicant profile by user id."""
    service = ApplicantService(db)
    return await service.get_applicant_profile_service(applicant_user_id)
