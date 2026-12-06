
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from app.core.enums import UserRole

from app.dependencies.auth import (
    get_current_user,
    require_roles
)

from app.models.user import User

from app.schemas.user import (
    UserResponse,
    UserUpdate,
    RoleUpdate
)

from app.services.auth_service import (
    get_user_by_id,
    update_user_profile,
    update_user_role
)


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# Get currently logged-in user
@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user


# Get user by ID
@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if (
        current_user.id != user_id
        and current_user.role != UserRole.ADMIN.value
    ):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot view this user profile"
        )

    user = get_user_by_id(db, user_id)

    if user is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


# Update user profile
@router.put(
    "/{user_id}",
    response_model=UserResponse
)
def update_profile(
    user_id: uuid.UUID,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if (
        current_user.id != user_id
        and current_user.role != UserRole.ADMIN.value
    ):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update this user profile"
        )

    user = get_user_by_id(db, user_id)

    if user is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return update_user_profile(
        db,
        user,
        user_data.name
    )


# Update user role - Admin only
@router.patch(
    "/{user_id}/role",
    response_model=UserResponse
)
def change_user_role(
    user_id: uuid.UUID,
    role_data: RoleUpdate,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
    db: Session = Depends(get_db)
):

    user = get_user_by_id(db, user_id)

    if user is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return update_user_role(
        db,
        user,
        role_data.role
    )
