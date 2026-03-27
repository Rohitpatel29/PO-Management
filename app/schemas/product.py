from decimal import Decimal

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    sku: str = Field(min_length=2, max_length=100)
    unit_price: Decimal = Field(gt=0)
    stock_level: int = Field(ge=0)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    sku: str | None = Field(default=None, min_length=2, max_length=100)
    unit_price: Decimal | None = Field(default=None, gt=0)
    stock_level: int | None = Field(default=None, ge=0)


class ProductResponse(ProductBase):
    id: int

    class Config:
        from_attributes = True
