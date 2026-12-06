import uuid
from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.project import Project
from app.schemas.member import MemberAdd, MemberResponse
from app.services.project_service import get_project_by_id
from app.services.project_service import is_project_member
from app.services.member_service import (
    get_project_members,
    add_project_member,
    remove_project_member
)


router = APIRouter(
    prefix="/projects",
    tags=["Project Members"]
)


def check_project_access(
    db: Session,
    project: Project,
    current_user: dict
):
    # Admin can access all projects
    if current_user["role"] == "admin":
        return

    # Owner can access
    if project.owner_id == current_user["id"]:
        return

    # Members can access
    if is_project_member(
        db,
        project.id,
        current_user["id"]
    ):
        return

    raise HTTPException(
        status_code=403,
        detail="You do not have access to this project"
    )


def check_project_management_permission(
    project: Project,
    current_user: dict
):
    # Admin can manage every project
    if current_user["role"] == "admin":
        return

    # Only project owner can manage members
    if project.owner_id == current_user["id"]:
        return

    raise HTTPException(
        status_code=403,
        detail="Only the project owner or admin can manage members"
    )


# LIST PROJECT MEMBERS
@router.get(
    "/{project_id}/members",
    response_model=list[MemberResponse]
)
def list_members(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    project = get_project_by_id(db, project_id)

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    check_project_access(
        db,
        project,
        current_user
    )

    return get_project_members(
        db,
        project_id
    )


# ADD PROJECT MEMBER
@router.post(
    "/{project_id}/members",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED
)
def add_member(
    project_id: uuid.UUID,
    member_data: MemberAdd,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    project = get_project_by_id(db, project_id)

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    check_project_management_permission(
        project,
        current_user
    )

    try:
        return add_project_member(
            db,
            project_id,
            member_data.user_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="User is already a member of this project"
        )


# REMOVE PROJECT MEMBER
@router.delete(
    "/{project_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_member(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    project = get_project_by_id(db, project_id)

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    check_project_management_permission(
        project,
        current_user
    )

    # Prevent removing the project owner from the member list
    if user_id == project.owner_id:
        raise HTTPException(
            status_code=400,
            detail="The project owner cannot be removed from the project"
        )

    try:
        remove_project_member(
            db,
            project_id,
            user_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    return None