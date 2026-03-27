from collections import defaultdict
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.product import Product
from app.models.purchase_order import PurchaseOrder, PurchaseOrderItem
from app.models.vendor import Vendor
from app.schemas.purchase_order import PurchaseOrderCreate, PurchaseOrderResponse
from app.services.po_service import calculate_po_amounts


router = APIRouter(
    prefix="/purchase-orders",
    tags=["Purchase Orders"],
    dependencies=[Depends(get_current_user)],
)


@router.post("", response_model=PurchaseOrderResponse, status_code=status.HTTP_201_CREATED)
def create_purchase_order(payload: PurchaseOrderCreate, db: Session = Depends(get_db)):
    try:
        vendor = db.query(Vendor).filter(Vendor.id == payload.vendor_id).first()
        if not vendor:
            raise HTTPException(status_code=400, detail="Vendor must exist")

        requested_qty: dict[int, int] = defaultdict(int)
        for item in payload.items:
            requested_qty[item.product_id] += item.quantity

        product_ids = list(requested_qty.keys())
        products = db.query(Product).filter(Product.id.in_(product_ids)).with_for_update().all()
        products_map = {product.id: product for product in products}

        for product_id, quantity in requested_qty.items():
            product = products_map.get(product_id)
            if not product:
                raise HTTPException(status_code=400, detail=f"Product {product_id} does not exist")
            if quantity <= 0:
                raise HTTPException(status_code=400, detail="Quantity must be positive")
            if product.stock_level < quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for product {product.name} ({product.sku})",
                )

        po = PurchaseOrder(
            reference_no=payload.reference_no.strip(),
            vendor_id=payload.vendor_id,
            status=payload.status,
            subtotal=0,
            tax_amount=0,
            total_amount=0,
        )
        db.add(po)
        db.flush()

        amount_items: list[tuple[int, Decimal]] = []
        for item in payload.items:
            product = products_map[item.product_id]
            unit_price = Decimal(product.unit_price).quantize(Decimal("0.01"))
            po_item = PurchaseOrderItem(
                po_id=po.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=unit_price,
            )
            db.add(po_item)
            amount_items.append((item.quantity, unit_price))
            products_map[item.product_id].stock_level -= item.quantity

        subtotal, tax_amount, total_amount = calculate_po_amounts(amount_items)
        po.subtotal = subtotal
        po.tax_amount = tax_amount
        po.total_amount = total_amount
        db.commit()
        db.refresh(po)

        return (
            db.query(PurchaseOrder)
            .options(joinedload(PurchaseOrder.items))
            .filter(PurchaseOrder.id == po.id)
            .first()
        )
    except HTTPException:
        raise
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="PO reference number already exists") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create purchase order") from exc


@router.get("", response_model=list[PurchaseOrderResponse])
def list_purchase_orders(db: Session = Depends(get_db)):
    try:
        return (
            db.query(PurchaseOrder)
            .options(joinedload(PurchaseOrder.items))
            .order_by(PurchaseOrder.id.desc())
            .all()
        )
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="Failed to fetch purchase orders") from exc


@router.get("/{po_id}", response_model=PurchaseOrderResponse)
def get_purchase_order(po_id: int, db: Session = Depends(get_db)):
    try:
        po = (
            db.query(PurchaseOrder)
            .options(joinedload(PurchaseOrder.items))
            .filter(PurchaseOrder.id == po_id)
            .first()
        )
        if not po:
            raise HTTPException(status_code=404, detail="Purchase order not found")
        return po
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="Failed to fetch purchase order") from exc
