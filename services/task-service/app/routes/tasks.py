from uuid import UUID

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.core.enums import TaskPriority, TaskStatus
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.services.task_service import (
    create_task,
    get_project_tasks,
    get_task_by_id,
    update_task,
    delete_task,
    assign_task_record,
    unassign_task_record,
    transition_task_status,
)
from app.services.service_clients import (
    verify_project_access,
    verify_sprint_belongs_to_project,
    verify_user_exists
)
from app.schemas.task_assignment import TaskAssignment
from app.schemas.task_status import TaskStatusUpdate    
from app.dependencies.workflow_permissions import validate_status_permission

import logging 
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Tasks"])


WRITE_ROLES = (
    "admin",
    "product_owner",
    "scrum_master",
)


def get_access_token(request: Request) -> str:
    authorization = request.headers.get("Authorization", "")

    if not authorization.startswith("Bearer "):
        from fastapi import HTTPException

        raise HTTPException(
            status_code=401,
            detail="Bearer token required",
        )

    return authorization.split(" ", 1)[1]


def check_project_access(
    project_id: UUID,
    request: Request,
):
    token = get_access_token(request)

    verify_project_access(
        project_id=str(project_id),
        access_token=token,
    )

    return token


def validate_sprint(
    sprint_id: UUID | None,
    project_id: UUID,
    token: str,
):
    if sprint_id is None:
        return

    verify_sprint_belongs_to_project(
        sprint_id=str(sprint_id),
        project_id=str(project_id),
        access_token=token,
    )


# ==================================================
# CREATE TASK
# ==================================================

@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskResponse,
    status_code=201,
)
def create_project_task(
    project_id: UUID,
    data: TaskCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    token = check_project_access(project_id, request)

    validate_sprint(
        sprint_id=data.sprint_id,
        project_id=project_id,
        token=token,
    )

    return create_task(
        db=db,
        project_id=project_id,
        user_id=UUID(current_user["id"]),
        data=data,
    )


# ==================================================
# LIST PROJECT TASKS
# ==================================================

@router.get(
    "/projects/{project_id}/tasks",
    response_model=list[TaskResponse],
)
def list_project_tasks(
    project_id: UUID,
    request: Request,
    sprint_id: UUID | None = None,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    assignee_id: UUID | None = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    token = check_project_access(project_id, request)

    # If filtering by sprint, verify that the sprint belongs to this project.
    validate_sprint(
        sprint_id=sprint_id,
        project_id=project_id,
        token=token,
    )

    return get_project_tasks(
        db=db,
        project_id=project_id,
        sprint_id=sprint_id,
        status=status.value if status else None,
        priority=priority.value if priority else None,
        assignee_id=assignee_id,
    )


# ==================================================
# GET TASK BY ID
# ==================================================

@router.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
)
def get_task(
    task_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    task = get_task_by_id(db, task_id)

    check_project_access(
        task.project_id,
        request,
    )

    return task


# ==================================================
# UPDATE TASK
# ==================================================

@router.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
)
def edit_task(
    task_id: UUID,
    data: TaskUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    task = get_task_by_id(db, task_id)

    token = check_project_access(
        task.project_id,
        request,
    )

    validate_sprint(
        sprint_id=data.sprint_id,
        project_id=task.project_id,
        token=token,
    )

    return update_task(
        db=db,
        task=task,
        data=data,
    )


# ==================================================
# DELETE TASK
# ==================================================

@router.delete(
    "/tasks/{task_id}",
    status_code=204,
)
def remove_task(
    task_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    task = get_task_by_id(db, task_id)

    check_project_access(
        task.project_id,
        request,
    )

    delete_task(db, task)

# ==================================================
# ASSIGN TASK
# ==================================================

# @router.patch(
#     "/tasks/{task_id}/assign",
#     response_model=TaskResponse,
# )

@router.patch(
    "/tasks/{task_id}/status",
    response_model=TaskResponse,
)
def update_task_status(
    task_id: UUID,
    data: TaskStatusUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    task = get_task_by_id(db, task_id)

    check_project_access(
        task.project_id,
        request,
    )

    # Check whether the user is allowed to update this task's status
    validate_status_permission(
        user=current_user,
        task=task,
        new_status=data.status.value,
    )

    # Validate transition and update status
    return transition_task_status(
        db=db,
        task=task,
        new_status=data.status.value,
    )

def assign_task_to_user(
    task_id: UUID,
    data: TaskAssignment,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    task = get_task_by_id(db, task_id)

    token = check_project_access(
        task.project_id,
        request,
    )

    verify_user_exists(
        user_id=str(data.assignee_id),
        access_token=token,
    )

    return assign_task_record(
        db=db,
        task=task,
        assignee_id=data.assignee_id,
    )
# ==================================================
# UNASSIGN TASK
# ==================================================

@router.patch(
    "/tasks/{task_id}/unassign",
    response_model=TaskResponse,
)
def unassign_task_from_user(
    task_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(*WRITE_ROLES)),
):
    task = get_task_by_id(db, task_id)

    check_project_access(
        task.project_id,
        request,
    )

    return unassign_task_record(
        db=db,
        task=task,
    )

# ==================================================
# UPDATE TASK STATUS
# ==================================================

@router.patch(
    "/tasks/{task_id}/status",
    response_model=TaskResponse,
)
def update_task_status(
    task_id: UUID,
    data: TaskStatusUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    task = get_task_by_id(db, task_id)

    check_project_access(
        task.project_id,
        request,
    )

    return transition_task_status(
        db=db,
        task=task,
        new_status=data.status.value,
    )