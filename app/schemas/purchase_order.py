from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class PurchaseOrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class PurchaseOrderCreate(BaseModel):
    reference_no: str = Field(min_length=3, max_length=50)
    vendor_id: int = Field(gt=0)
    status: str = Field(default="PENDING", min_length=2, max_length=50)
    items: list[PurchaseOrderItemCreate] = Field(min_length=1)

    @field_validator("status")
    @classmethod
    def status_must_be_clean(cls, value: str) -> str:
        return value.strip().upper()


class PurchaseOrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    price: Decimal
    line_total: Decimal

    class Config:
        from_attributes = True


class PurchaseOrderResponse(BaseModel):
    id: int
    reference_no: str
    vendor_id: int
    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    status: str
    items: list[PurchaseOrderItemResponse]

    class Config:
        from_attributes = True
