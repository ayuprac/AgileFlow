import pytest

from fastapi import HTTPException

from app.dependencies.workflow_permissions import validate_status_permission
from tests.test_helpers import create_test_task


DEVELOPER_A = "11111111-1111-1111-1111-111111111111"
DEVELOPER_B = "22222222-2222-2222-2222-222222222222"


def test_developer_can_update_own_task(db_session):
    task = create_test_task(
        db_session,
        assignee_id=DEVELOPER_A,
    )

    user = {
        "id": DEVELOPER_A,
        "role": "developer",
    }

    # Should not raise an exception
    validate_status_permission(
        user=user,
        task=task,
        new_status="in_progress",
    )


def test_developer_cannot_update_other_task(db_session):
    task = create_test_task(
        db_session,
        assignee_id=DEVELOPER_B,
    )

    user = {
        "id": DEVELOPER_A,
        "role": "developer",
    }

    with pytest.raises(HTTPException) as error:
        validate_status_permission(
            user=user,
            task=task,
            new_status="in_progress",
        )

    assert error.value.status_code == 403


def test_developer_cannot_update_unassigned_task(db_session):
    task = create_test_task(
        db_session,
        assignee_id=None,
    )

    user = {
        "id": DEVELOPER_A,
        "role": "developer",
    }

    with pytest.raises(HTTPException) as error:
        validate_status_permission(
            user=user,
            task=task,
            new_status="in_progress",
        )

    assert error.value.status_code == 403


def test_developer_cannot_mark_task_done(db_session):
    task = create_test_task(
        db_session,
        assignee_id=DEVELOPER_A,
        status="in_review",
    )

    user = {
        "id": DEVELOPER_A,
        "role": "developer",
    }

    with pytest.raises(HTTPException) as error:
        validate_status_permission(
            user=user,
            task=task,
            new_status="done",
        )

    assert error.value.status_code == 403


@pytest.mark.parametrize(
    "role",
    ["admin", "product_owner", "scrum_master"],
)
def test_managers_can_update_any_task(db_session, role):
    task = create_test_task(
        db_session,
        assignee_id=DEVELOPER_B,
    )

    user = {
        "id": DEVELOPER_A,
        "role": role,
    }

    # Managers should be allowed
    validate_status_permission(
        user=user,
        task=task,
        new_status="in_progress",
    )