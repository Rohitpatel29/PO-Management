from pydantic import BaseModel, Field


class VendorBase(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    contact: str = Field(min_length=3, max_length=255)
    rating: float = Field(ge=0, le=5)


class VendorCreate(VendorBase):
    pass


class VendorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    contact: str | None = Field(default=None, min_length=3, max_length=255)
    rating: float | None = Field(default=None, ge=0, le=5)


class VendorResponse(VendorBase):
    id: int

    class Config:
        from_attributes = True
