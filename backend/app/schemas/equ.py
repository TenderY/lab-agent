
from pydantic import BaseModel, ConfigDict, Field

class EquipmentResponse(BaseModel):
    id: int
    lab_id: int
    lab_name: str | None = None
    name: str
    description: str | None = None
    img: str | None = None
    specification: str | None = None
    quantity: int = 1
    status: int = 1

    model_config = ConfigDict(from_attributes=True)

class EquipmentListResponse(BaseModel):
    total: int = 0
    equipments: list[EquipmentResponse]

class EquipmentCreateRequest(BaseModel):
    lab_id: int
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    img: str | None = None
    specification: str | None = Field(default=None, max_length=255)
    quantity: int = Field(default=1, ge=0)
    status: int = Field(default=1, ge=0, le=1)

class EquipmentUpdateRequest(BaseModel):
    lab_id: int | None = None
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    img: str | None = None
    specification: str | None = Field(default=None, max_length=255)
    quantity: int | None = Field(default=None, ge=0)
    status: int | None = Field(default=None, ge=0, le=1)