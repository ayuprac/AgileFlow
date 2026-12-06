from uuid import UUID

from pydantic import BaseModel


class TaskAssignment(BaseModel):
    assignee_id: UUID