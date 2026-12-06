import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MemberAdd(BaseModel):

    user_id: uuid.UUID


class MemberResponse(BaseModel):

    project_id: uuid.UUID
    user_id: uuid.UUID
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)