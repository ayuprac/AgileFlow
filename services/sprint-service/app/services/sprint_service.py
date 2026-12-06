from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.sprint import Sprint
from app.schemas.sprint import SprintCreate, SprintUpdate
from app.core.enums import SprintStatus

def create_sprint(
    db: Session,
    project_id: UUID,
    user_id: UUID,
    data: SprintCreate,
):
    sprint = Sprint(
        project_id=project_id,
        name=data.name,
        goal=data.goal,
        start_date=data.start_date,
        end_date=data.end_date,
        created_by=user_id,
    )

    db.add(sprint)

    try:
        db.commit()
        db.refresh(sprint)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="A sprint with this name already exists in this project",
        )

    return sprint


def get_project_sprints(db: Session, project_id: UUID):
    statement = (
        select(Sprint)
        .where(Sprint.project_id == project_id)
        .order_by(Sprint.start_date)
    )

    return db.scalars(statement).all()


def get_sprint_by_id(db: Session, sprint_id: UUID):
    sprint = db.get(Sprint, sprint_id)

    if sprint is None:
        raise HTTPException(
            status_code=404,
            detail="Sprint not found",
        )

    return sprint


def update_sprint(
    db: Session,
    sprint: Sprint,
    data: SprintUpdate,
):
    update_data = data.model_dump(exclude_unset=True)

    # Do not allow updating completed or cancelled sprints
    if sprint.status in [
        SprintStatus.COMPLETED.value,
        SprintStatus.CANCELLED.value,
    ]:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot update sprint with status '{sprint.status}'",
        )

    # Prevent date changes once a sprint has started
    if sprint.status == SprintStatus.ACTIVE.value:
        date_fields = {"start_date", "end_date"}

        if date_fields.intersection(update_data.keys()):
            raise HTTPException(
                status_code=409,
                detail="Sprint dates cannot be changed after sprint has started",
            )

    # Calculate final dates
    final_start_date = update_data.get(
        "start_date", sprint.start_date
    )

    final_end_date = update_data.get(
        "end_date", sprint.end_date
    )

    if final_end_date < final_start_date:
        raise HTTPException(
            status_code=422,
            detail="End date cannot be before start date",
        )

    # Apply changes
    for field, value in update_data.items():
        setattr(sprint, field, value)

    try:
        db.commit()
        db.refresh(sprint)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Sprint update conflicts with existing data",
        )

    return sprint


def delete_sprint(db: Session, sprint: Sprint):
    db.delete(sprint)
    db.commit()

    return True