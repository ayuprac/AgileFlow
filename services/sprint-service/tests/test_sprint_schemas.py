import pytest
from pydantic import ValidationError

from app.schemas.sprint import SprintCreate, SprintUpdate


def test_valid_sprint_creation():
    sprint = SprintCreate(
        name="Sprint 1",
        goal="Complete authentication",
        start_date="2026-11-20",
        end_date="2026-12-04",
    )

    assert sprint.name == "Sprint 1"


def test_sprint_name_cannot_be_empty():
    with pytest.raises(ValidationError):
        SprintCreate(
            name="   ",
            goal="Testing",
            start_date="2026-11-20",
            end_date="2026-12-04",
        )


def test_end_date_cannot_be_before_start_date():
    with pytest.raises(ValidationError):
        SprintCreate(
            name="Sprint 1",
            goal="Testing",
            start_date="2026-12-10",
            end_date="2026-12-01",
        )


def test_empty_update_is_rejected():
    with pytest.raises(ValidationError):
        SprintUpdate()


def test_valid_partial_update():
    update = SprintUpdate(name="Sprint Updated")

    assert update.name == "Sprint Updated"
    assert update.start_date is None