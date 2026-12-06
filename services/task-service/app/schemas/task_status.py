from pydantic import BaseModel

from app.core.enums import TaskStatus


class TaskStatusUpdate(BaseModel):
    status: TaskStatus