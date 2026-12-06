from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.enums import SprintStatus


class SprintCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    goal: str | None = None
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date")

        if not self.name.strip():
            raise ValueError("Sprint name cannot be empty")

        self.name = self.name.strip()
        return self


class SprintUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    goal: str | None = None
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not any(
            value is not None
            for value in [
                self.name,
                self.goal,
                self.start_date,
                self.end_date,
            ]
        ):
            raise ValueError("At least one field must be provided")

        if self.name is not None:
            self.name = self.name.strip()

            if not self.name:
                raise ValueError("Sprint name cannot be empty")

        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("End date cannot be before start date")

        return self


class SprintResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    name: str
    goal: str | None
    start_date: date
    end_date: date
    status: SprintStatus
    created_by: UUID
    created_at: datetime
    updated_at: datetime