from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.core.enums import SprintStatus
from app.services.sprint_lifecycle import (
    start_sprint,
    complete_sprint,
    cancel_sprint,
)


def create_mock_sprint(status):
    sprint = MagicMock()
    sprint.status = status
    sprint.project_id = "project-123"
    sprint.id = "sprint-123"
    sprint.name = "Sprint 1"
    return sprint


def create_mock_db(active_sprint=None):
    db = MagicMock()
    query_result = MagicMock()
    query_result.first.return_value = active_sprint
    db.scalars.return_value = query_result
    return db


def test_start_planning_sprint():
    sprint = create_mock_sprint(SprintStatus.PLANNING.value)
    db = create_mock_db()

    result = start_sprint(db, sprint)

    assert result.status == SprintStatus.ACTIVE.value
    db.commit.assert_called_once()


def test_cannot_start_active_sprint():
    sprint = create_mock_sprint(SprintStatus.ACTIVE.value)
    db = create_mock_db()

    with pytest.raises(HTTPException) as exc:
        start_sprint(db, sprint)

    assert exc.value.status_code == 409


def test_complete_active_sprint():
    sprint = create_mock_sprint(SprintStatus.ACTIVE.value)
    db = create_mock_db()

    result = complete_sprint(db, sprint)

    assert result.status == SprintStatus.COMPLETED.value
    db.commit.assert_called_once()


def test_cannot_complete_planning_sprint():
    sprint = create_mock_sprint(SprintStatus.PLANNING.value)
    db = create_mock_db()

    with pytest.raises(HTTPException) as exc:
        complete_sprint(db, sprint)

    assert exc.value.status_code == 409


def test_cancel_planning_sprint():
    sprint = create_mock_sprint(SprintStatus.PLANNING.value)
    db = create_mock_db()

    result = cancel_sprint(db, sprint)

    assert result.status == SprintStatus.CANCELLED.value
    db.commit.assert_called_once()


def test_cannot_cancel_completed_sprint():
    sprint = create_mock_sprint(SprintStatus.COMPLETED.value)
    db = create_mock_db()

    with pytest.raises(HTTPException) as exc:
        cancel_sprint(db, sprint)

    assert exc.value.status_code == 409


def test_cannot_start_when_another_sprint_is_active():
    sprint = create_mock_sprint(SprintStatus.PLANNING.value)

    another_active_sprint = MagicMock()
    another_active_sprint.name = "Sprint 1"

    db = create_mock_db(active_sprint=another_active_sprint)

    with pytest.raises(HTTPException) as exc:
        start_sprint(db, sprint)

    assert exc.value.status_code == 409
    assert "already has an active sprint" in exc.value.detail