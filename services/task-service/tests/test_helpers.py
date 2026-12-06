from uuid import uuid4, UUID

from app.models.task import Task


def create_test_task(
    db,
    project_id=None,
    assignee_id=None,
    status="todo",
):
    if isinstance(project_id, str):
        project_id = UUID(project_id)
    if isinstance(assignee_id, str):
        assignee_id = UUID(assignee_id)

    task = Task(
        id=uuid4(),
        project_id=project_id or uuid4(),
        title="Test task",
        description="Test description",
        status=status,
        priority="medium",
        assignee_id=assignee_id,
        created_by=uuid4(),
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task