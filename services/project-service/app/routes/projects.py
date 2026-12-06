import uuid

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
#from app.core.enums import UserRole

from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse
)

from app.services.project_service import (
    create_project,
    get_user_projects,
    get_project_by_id,
    update_project,
    delete_project,
    is_project_member
)


router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)


# CREATE PROJECT
@router.post(
    "/",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(
        require_roles("admin", "product_owner", "scrum_master")
    )
):

    try:
        project = create_project(
            db,
            project_data,
            current_user["id"]
        )

        return project

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Project key already exists"
        )


# LIST PROJECTS
@router.get(
    "/",
    response_model=list[ProjectResponse]
)
def list_projects(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    return get_user_projects(
        db,
        current_user["id"]
    )


# GET PROJECT BY ID
@router.get(
    "/{project_id}",
    response_model=ProjectResponse
)
def get_project(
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

    # Admin can access every project
    if current_user["role"] == "admin":
        return project

    # Owner or member can access
    if (
        project.owner_id == current_user["id"]
        or is_project_member(
            db,
            project_id,
            current_user["id"]
        )
    ):
        return project

    raise HTTPException(
        status_code=403,
        detail="You do not have access to this project"
    )


# UPDATE PROJECT
@router.put(
    "/{project_id}",
    response_model=ProjectResponse
)
def update_existing_project(
    project_id: uuid.UUID,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    project = get_project_by_id(db, project_id)

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    # Only admin or project owner can update
    if (
        current_user["role"] != "admin"
        and project.owner_id != current_user["id"]
    ):
        raise HTTPException(
            status_code=403,
            detail="Only the project owner or admin can update this project"
        )

    return update_project(
        db,
        project,
        project_data
    )


# DELETE PROJECT
@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_existing_project(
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

    # Only admin or project owner can delete
    if (
        current_user["role"] != "admin"
        and project.owner_id != current_user["id"]
    ):
        raise HTTPException(
            status_code=403,
            detail="Only the project owner or admin can delete this project"
        )

    delete_project(db, project)

    return None