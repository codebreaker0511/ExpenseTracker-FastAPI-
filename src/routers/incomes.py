from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from src.database import get_db
from src.dependencies.auth import get_current_user_id
from src.models import Income
from src.schema import IncomeCreate, IncomeRead

router = APIRouter(
    prefix="/incomes",
    tags=["Income"],
)


@router.post(
    "/",
    response_model=IncomeRead,
    status_code=status.HTTP_201_CREATED,
)
def create_income(
    payload: IncomeCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    income = Income(
        user_id=user_id,
        amount=payload.amount,
        income_date=payload.income_date,
    )

    db.add(income)
    db.commit()
    db.refresh(income)

    return income


@router.get("/", response_model=list[IncomeRead])
def get_incomes(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    statement = (
        select(Income)
        .where(Income.user_id == user_id)
        .order_by(
            Income.income_date.desc(),
            Income.id.desc(),
        )
    )

    return db.scalars(statement).all()
