from sqlalchemy import Column, Float, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    contact = Column(String(255), nullable=False)
    rating = Column(Float, nullable=False, default=0.0)

    purchase_orders = relationship("PurchaseOrder", back_populates="vendor")
