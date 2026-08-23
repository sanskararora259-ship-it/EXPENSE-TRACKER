from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import SessionLocal
from auth import get_current_user

router = APIRouter(
    prefix="/budget",
    tags=["Budget"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def create_budget(
    budget: schemas.BudgetCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    new_budget = crud.create_budget(db, budget, current_user.id)

    if not new_budget:
        raise HTTPException(
            status_code=400,
            detail="Budget already exists."
        )

    return new_budget

@router.get("/")
def get_budget(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    budget = crud.get_budget(
        db=db,
        user_id=current_user.id
    )

    if not budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found"
        )

    return budget  
@router.put("/")
def update_budget(
    budget: schemas.BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    updated_budget = crud.update_budget(
        db=db,
        budget=budget,
        user_id=current_user.id
    )

    if not updated_budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found"
        )

    return updated_budget 
@router.delete("/")
def delete_budget(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    deleted = crud.delete_budget(
        db=db,
        user_id=current_user.id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Budget not found"
        )

    return {
        "message": "Budget deleted successfully"
    }
@router.get(
    "/summary",
    response_model=schemas.BudgetSummaryResponse
)
def get_budget_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    summary = crud.get_budget_summary(
        db=db,
        user_id=current_user.id
    )

    if not summary:
        raise HTTPException(
            status_code=404,
            detail="Budget not found"
        )

    return summary