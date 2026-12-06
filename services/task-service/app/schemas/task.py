from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.enums import TaskPriority, TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    sprint_id: UUID | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: date | None = None

    @model_validator(mode="after")
    def validate_task(self):
        if not self.title.strip():
            raise ValueError("Task title cannot be empty")

        self.title = self.title.strip()
        return self


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    sprint_id: UUID | None = None
    priority: TaskPriority | None = None
    due_date: date | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        if self.title is not None:
            self.title = self.title.strip()

            if not self.title:
                raise ValueError("Task title cannot be empty")
        if "title" in self.model_fields_set and self.title is None:
            raise ValueError("Task title cannot be null")

        if "priority" in self.model_fields_set and self.priority is None:
            raise ValueError("Task priority cannot be null")

        return self


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    sprint_id: UUID | None
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    assignee_id: UUID | None
    created_by: UUID
    due_date: date | None
    created_at: datetime
    updated_at: datetime