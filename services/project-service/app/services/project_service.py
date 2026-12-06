import uuid

from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.project_member import ProjectMember
from app.schemas.project import ProjectCreate, ProjectUpdate


def create_project(
    db: Session,
    project_data: ProjectCreate,
    owner_id: uuid.UUID
):
    new_project = Project(
        name=project_data.name,
        key=project_data.key.upper(),
        description=project_data.description,
        owner_id=owner_id
    )

    db.add(new_project)
    db.flush()

    # Automatically add the project creator as a project member
    new_member = ProjectMember(
        project_id=new_project.id,
        user_id=owner_id
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_project)

    return new_project


def get_user_projects(db: Session, user_id: uuid.UUID):
    statement = (
        select(Project)
        .outerjoin(
            ProjectMember,
            Project.id == ProjectMember.project_id
        )
        .where(
            or_(
                Project.owner_id == user_id,
                ProjectMember.user_id == user_id
            )
        )
        .distinct()
        .order_by(Project.created_at.desc())
    )

    return db.scalars(statement).all()


def get_project_by_id(db: Session, project_id: uuid.UUID):
    statement = select(Project).where(Project.id == project_id)
    return db.scalar(statement)


def update_project(
    db: Session,
    project: Project,
    project_data: ProjectUpdate
):
    update_data = project_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)

    return project


def delete_project(db: Session, project: Project):
    db.delete(project)
    db.commit()


def is_project_member(
    db: Session,
    project_id: uuid.UUID,
    user_id: uuid.UUID
) -> bool:
    statement = select(ProjectMember).where(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == user_id
    )

    return db.scalar(statement) is not None