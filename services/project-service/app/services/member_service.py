import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project_member import ProjectMember


def get_project_members(
    db: Session,
    project_id: uuid.UUID
):
    statement = (
        select(ProjectMember)
        .where(ProjectMember.project_id == project_id)
        .order_by(ProjectMember.joined_at.asc())
    )

    return db.scalars(statement).all()


def get_project_member(
    db: Session,
    project_id: uuid.UUID,
    user_id: uuid.UUID
):
    statement = select(ProjectMember).where(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == user_id
    )

    return db.scalar(statement)


def add_project_member(
    db: Session,
    project_id: uuid.UUID,
    user_id: uuid.UUID
):
    existing_member = get_project_member(
        db,
        project_id,
        user_id
    )

    if existing_member:
        raise ValueError("User is already a member of this project")

    new_member = ProjectMember(
        project_id=project_id,
        user_id=user_id
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return new_member


def remove_project_member(
    db: Session,
    project_id: uuid.UUID,
    user_id: uuid.UUID
):
    member = get_project_member(
        db,
        project_id,
        user_id
    )

    if member is None:
        raise ValueError("User is not a member of this project")

    db.delete(member)
    db.commit()