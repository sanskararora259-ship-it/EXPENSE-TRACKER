from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import schemas
import models

import crud
from database import SessionLocal
from auth import get_current_user
import models

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/monthly")
def get_monthly_analytics(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    print("\n🔥 MONTHLY ROUTE HIT")
    print("USER ID:", current_user.id)
    print("YEAR:", year)
    print("MONTH:", month)

    result = crud.monthly_analytics(
        db=db,
        owner_id=current_user.id,
        year=year,
        month=month
    )

    print("🔥 CRUD RESULT:")
    print(result)
    print("🔥 RESULT KEYS:", list(result.keys()))

    return result

@router.get("/category")
def get_category_analytics(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.category_analytics(db, current_user.id)


@router.get("/trend")
def get_monthly_trend(
    year: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.monthly_trend(db, current_user.id, year)


@router.get("/top-expenses")
def get_top_expenses(
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.top_expenses(db, current_user.id, limit)


@router.get("/category-percentage")
def get_category_percentage(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.category_percentage(db, current_user.id)

# -------------------------
# AI INSIGHTS
# -------------------------

# -------------------------
# AI INSIGHTS
# -------------------------

# -------------------------
# AI INSIGHTS
# -------------------------

@router.get(
    "/ai-insights",
    response_model=schemas.AIInsightsResponse
)
def get_ai_insights(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.generate_ai_insights(
        db=db,
        owner_id=current_user.id,
        year=year,
        month=month
    )