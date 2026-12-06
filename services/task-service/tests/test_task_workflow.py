import pytest

from fastapi import HTTPException

from app.services.task_service import transition_task_status
from tests.test_helpers import create_test_task


@pytest.mark.parametrize(
    "current_status,new_status",
    [
        ("todo", "in_progress"),
        ("in_progress", "in_review"),
        ("in_review", "done"),
        ("in_review", "in_progress"),
    ],
)
def test_valid_transitions(
    db_session,
    current_status,
    new_status,
):
    task = create_test_task(
        db_session,
        status=current_status,
    )

    result = transition_task_status(
        db=db_session,
        task=task,
        new_status=new_status,
    )

    assert result.status == new_status


@pytest.mark.parametrize(
    "current_status,new_status",
    [
        ("todo", "done"),
        ("todo", "in_review"),
        ("in_progress", "done"),
        ("in_progress", "todo"),
        ("done", "todo"),
        ("done", "in_progress"),
    ],
)
def test_invalid_transitions(
    db_session,
    current_status,
    new_status,
):
    task = create_test_task(
        db_session,
        status=current_status,
    )

    with pytest.raises(HTTPException) as error:
        transition_task_status(
            db=db_session,
            task=task,
            new_status=new_status,
        )

    assert error.value.status_code == 409