from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.schemas.sprint import SprintCreate, SprintUpdate, SprintResponse
from app.services.sprint_service import (
    create_sprint,
    get_project_sprints,
    get_sprint_by_id,
    update_sprint,
    delete_sprint,
)
from app.services.sprint_lifecycle import (
    start_sprint,
    complete_sprint,
    cancel_sprint,
)
from app.services.project_client import verify_project_access


router = APIRouter(tags=["Sprints"])


WRITE_ROLES = (
    "admin",
    "product_owner",
    "scrum_master",
)


def check_project_access(
    project_id: UUID,
    request: Request,
    current_user: dict,
):
    token = request.headers.get("Authorization", "")

    if not token.startswith("Bearer "):
        from fastapi import HTTPException

        raise HTTPException(
            status_code=401,
            detail="Bearer token required",
        )

    access_token = token.split(" ", 1)[1]

    verify_project_access(
        project_id=str(project_id),
        access_token=access_token,
    )


# --------------------------------------------------
# CREATE SPRINT
# --------------------------------------------------

@router.post(
    "/projects/{project_id}/sprints",
    response_model=SprintResponse,
    status_code=201,
)
def create_project_sprint(
    project_id: UUID,
    data: SprintCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    check_project_access(project_id, request, current_user)

    return create_sprint(
        db=db,
        project_id=project_id,
        user_id=UUID(current_user["id"]),
        data=data,
    )


# --------------------------------------------------
# GET ALL SPRINTS OF A PROJECT
# --------------------------------------------------

@router.get(
    "/projects/{project_id}/sprints",
    response_model=list[SprintResponse],
)
def list_project_sprints(
    project_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    check_project_access(project_id, request, current_user)

    return get_project_sprints(db, project_id)


# --------------------------------------------------
# GET SPRINT BY ID
# --------------------------------------------------

@router.get(
    "/sprints/{sprint_id}",
    response_model=SprintResponse,
)
def get_sprint(
    sprint_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    sprint = get_sprint_by_id(db, sprint_id)

    check_project_access(
        sprint.project_id,
        request,
        current_user,
    )

    return sprint


# --------------------------------------------------
# UPDATE SPRINT
# --------------------------------------------------

@router.put(
    "/sprints/{sprint_id}",
    response_model=SprintResponse,
)
def edit_sprint(
    sprint_id: UUID,
    data: SprintUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    sprint = get_sprint_by_id(db, sprint_id)

    check_project_access(
        sprint.project_id,
        request,
        current_user,
    )

    return update_sprint(
        db=db,
        sprint=sprint,
        data=data,
    )


# --------------------------------------------------
# DELETE SPRINT
# --------------------------------------------------

@router.delete(
    "/sprints/{sprint_id}",
    status_code=204,
)
def remove_sprint(
    sprint_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    sprint = get_sprint_by_id(db, sprint_id)

    check_project_access(
        sprint.project_id,
        request,
        current_user,
    )

    delete_sprint(db, sprint)

# --------------------------------------------------
# START SPRINT
# --------------------------------------------------

@router.post(
    "/sprints/{sprint_id}/start",
    response_model=SprintResponse,
)
def start_sprint_endpoint(
    sprint_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    sprint = get_sprint_by_id(db, sprint_id)

    check_project_access(
        sprint.project_id,
        request,
        current_user,
    )

    return start_sprint(db, sprint)

# --------------------------------------------------
# COMPLETE SPRINT
# --------------------------------------------------

@router.post(
    "/sprints/{sprint_id}/complete",
    response_model=SprintResponse,
)
def complete_sprint_endpoint(
    sprint_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    sprint = get_sprint_by_id(db, sprint_id)

    check_project_access(
        sprint.project_id,
        request,
        current_user,
    )

    return complete_sprint(db, sprint)

# --------------------------------------------------
# CANCEL SPRINT
# --------------------------------------------------

@router.post(
    "/sprints/{sprint_id}/cancel",
    response_model=SprintResponse,
)
def cancel_sprint_endpoint(
    sprint_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    sprint = get_sprint_by_id(db, sprint_id)

    check_project_access(
        sprint.project_id,
        request,
        current_user,
    )

    return cancel_sprint(db, sprint)