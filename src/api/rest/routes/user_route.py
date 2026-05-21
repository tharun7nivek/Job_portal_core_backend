"""Routes for the authenticated user's account context."""

from fastapi import APIRouter, Depends

from src.api.utils.auth_verification import get_current_user

router = APIRouter(tags=["users"])


@router.get("/me")
async def get_me(current_user=Depends(get_current_user)):
    """Return the current user's identity and role."""
    role = current_user.role.value if hasattr(current_user.role, "value") else current_user.role

    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": role,
    }
