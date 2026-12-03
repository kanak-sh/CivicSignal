
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class DepartmentCreate(BaseModel):
    """Fields required to create a department."""

    name: str = Field(min_length=2, max_length=100)
    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Department name must contain at least 2 characters.")
        return value


class DepartmentUpdate(BaseModel):
    """Fields an administrator can update."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if len(value) < 2:
                raise ValueError("Department name must contain at least 2 characters.")
        return value

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("Department name cannot be null.")

        return self


class DepartmentResponse(BaseModel):
    """Department information returned by the API."""

    id: UUID
    name: str
    description: str | None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class DepartmentStatusUpdate(BaseModel):
    """Request to activate or deactivate a department."""

    is_active: bool
