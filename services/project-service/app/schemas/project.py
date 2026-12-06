import uuid
from datetime import datetime

# from pydantic import BaseModel, Field, ConfigDict
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator


# class ProjectCreate(BaseModel):

#     name: str = Field(min_length=2, max_length=150)

#     key: str = Field(
#         min_length=2,
#         max_length=10,
#         pattern="^[A-Za-z0-9]+$"
#     )

#     description: str | None = None
class ProjectCreate(BaseModel):

    name: str = Field(min_length=2, max_length=150)

    key: str = Field(
        min_length=2,
        max_length=10,
        pattern="^[A-Za-z0-9]+$"
    )

    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Project name cannot be empty")

        return value

    @field_validator("key")
    @classmethod
    def normalize_key(cls, value):
        return value.strip().upper()


# class ProjectUpdate(BaseModel):

#     name: str | None = Field(
#         default=None,
#         min_length=2,
#         max_length=150
#     )

#     description: str | None = None

#     is_active: bool | None = None

class ProjectUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    description: str | None = None

    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Project name cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_update_fields(self):

        update_data = self.model_dump(exclude_unset=True)

        if not update_data:
            raise ValueError("At least one field must be provided")

        if "is_active" in update_data and update_data["is_active"] is None:
            raise ValueError("is_active cannot be null")

        return self

class ProjectResponse(BaseModel):

    id: uuid.UUID
    name: str
    key: str
    description: str | None
    owner_id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)