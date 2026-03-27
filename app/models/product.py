from sqlalchemy import Column, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    sku = Column(String(100), nullable=False, unique=True, index=True)
    unit_price = Column(Numeric(12, 2), nullable=False)
    stock_level = Column(Integer, nullable=False, default=0)

    po_items = relationship("PurchaseOrderItem", back_populates="product")
