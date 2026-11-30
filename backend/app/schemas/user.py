
from pydantic import BaseModel, Field, model_validator


class UserProfileUpdate(BaseModel):
    """Fields a citizen is allowed to update."""

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    phone: str | None = Field(
        default=None,
        max_length=15,
    )

    @model_validator(mode="after")
    def validate_update(self):
        """Require at least one valid profile field."""

        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        if "full_name" in self.model_fields_set and self.full_name is None:
            raise ValueError("Full name cannot be empty.")

        return self


class PasswordChange(BaseModel):
    """Data required to change an account password."""

    current_password: str = Field(
        min_length=8,
        max_length=128,
    )

    new_password: str = Field(
        min_length=8,
        max_length=128,
    )

    @model_validator(mode="after")
    def validate_new_password(self):
        """Ensure the new password differs from the current one."""

        if self.current_password == self.new_password:
            raise ValueError(
                "New password must be different from the current password."
            )

        return self
