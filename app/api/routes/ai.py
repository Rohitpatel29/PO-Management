from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_current_user


router = APIRouter(prefix="/ai", tags=["AI"], dependencies=[Depends(get_current_user)])


@router.get("/description")
def generate_description(product_name: str):
    try:
        clean_name = product_name.strip()
        if not clean_name:
            raise HTTPException(status_code=400, detail="product_name is required")
        return {
            "description": (
                f"{clean_name} is designed to support stable and efficient procurement operations. "
                f"It offers reliable quality and consistent value for long-term supply planning."
            )
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to generate product description") from exc
