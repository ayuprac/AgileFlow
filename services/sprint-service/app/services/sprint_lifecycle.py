from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.enums import SprintStatus
from app.models.sprint import Sprint
from sqlalchemy import select

def start_sprint(db: Session, sprint: Sprint):
    # Rule 1: Only Planning sprints can start
    if sprint.status != SprintStatus.PLANNING.value:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot start sprint with status '{sprint.status}'",
        )

    # Rule 2: Check for another active sprint in the same project
    statement = select(Sprint).where(
        Sprint.project_id == sprint.project_id,
        Sprint.status == SprintStatus.ACTIVE.value,
        Sprint.id != sprint.id,
    )

    active_sprint = db.scalars(statement).first()

    if active_sprint is not None:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Project already has an active sprint: "
                f"{active_sprint.name}"
            ),
        )

    # Rule 3: Start the sprint
    sprint.status = SprintStatus.ACTIVE.value

    db.commit()
    db.refresh(sprint)

    return sprint


def complete_sprint(db: Session, sprint: Sprint):
    if sprint.status != SprintStatus.ACTIVE.value:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot complete sprint with status '{sprint.status}'",
        )

    sprint.status = SprintStatus.COMPLETED.value

    db.commit()
    db.refresh(sprint)

    return sprint


def cancel_sprint(db: Session, sprint: Sprint):
    if sprint.status not in [
        SprintStatus.PLANNING.value,
        SprintStatus.ACTIVE.value,
    ]:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot cancel sprint with status '{sprint.status}'",
        )

    sprint.status = SprintStatus.CANCELLED.value

    db.commit()
    db.refresh(sprint)

    return sprint