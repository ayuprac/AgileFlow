from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate

# Allowed task status transitions
ALLOWED_TRANSITIONS = {
    "todo": ["in_progress"],
    "in_progress": ["in_review"],
    "in_review": ["in_progress", "done"],
    "done": [],
}


def transition_task_status(
    db: Session,
    task: Task,
    new_status: str,
):
    current_status = task.status

    allowed_statuses = ALLOWED_TRANSITIONS.get(
        current_status,
        [],
    )

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Invalid status transition: "
                f"{current_status} -> {new_status}"
            ),
        )

    task.status = new_status

    db.commit()
    db.refresh(task)

    return task


def create_task(
    db: Session,
    project_id: UUID,
    user_id: UUID,
    data: TaskCreate,
):
    task = Task(
        project_id=project_id,
        sprint_id=data.sprint_id,
        title=data.title,
        description=data.description,
        priority=data.priority.value,
        due_date=data.due_date,
        created_by=user_id,
    )

    db.add(task)

    try:
        db.commit()
        db.refresh(task)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Task could not be created due to a data conflict",
        )

    return task


def get_project_tasks(
    db: Session,
    project_id: UUID,
    sprint_id: UUID | None = None,
    status: str | None = None,
    priority: str | None = None,
    assignee_id: UUID | None = None,
):
    statement = select(Task).where(Task.project_id == project_id)

    if sprint_id is not None:
        statement = statement.where(Task.sprint_id == sprint_id)

    if status is not None:
        statement = statement.where(Task.status == status)

    if priority is not None:
        statement = statement.where(Task.priority == priority)

    if assignee_id is not None:
        statement = statement.where(Task.assignee_id == assignee_id)

    statement = statement.order_by(Task.created_at.desc())

    return db.scalars(statement).all()


def get_task_by_id(db: Session, task_id: UUID):
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return task


def update_task(
    db: Session,
    task: Task,
    data: TaskUpdate,
):
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field == "priority" and value is not None:
            value = value.value

        setattr(task, field, value)

    try:
        db.commit()
        db.refresh(task)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Task update conflict",
        )

    return task


def delete_task(db: Session, task: Task):
    db.delete(task)
    db.commit()


def assign_task_record(
    db: Session,
    task: Task,
    assignee_id: UUID,
):
    task.assignee_id = assignee_id

    db.commit()
    db.refresh(task)

    return task


def unassign_task_record(
    db: Session,
    task: Task,
):
    task.assignee_id = None

    db.commit()
    db.refresh(task)

    return task