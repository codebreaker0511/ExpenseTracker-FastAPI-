
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database import get_db
from src.dependencies.auth import get_current_user_id
from src.models import Category, Expense
from src.schema import ExpenseCreate, ExpenseRead

router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"],
)


@router.post(
    "/",
    response_model=ExpenseRead,
    status_code=status.HTTP_201_CREATED,
)
def create_expense(
    payload: ExpenseCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    category = db.scalar(
        select(Category.id).where(
            Category.id == payload.category_id,
            Category.user_id == user_id,
        )
    )

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found",
        )

    expense = Expense(
        user_id=user_id,
        category_id=payload.category_id,
        title=payload.title,
        amount=payload.amount,
        expense_date=payload.expense_date,
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense


@router.get("/", response_model=list[ExpenseRead])
def get_expenses(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    statement = (
        select(Expense)
        .where(Expense.user_id == user_id)
        .order_by(
            Expense.expense_date.desc(),
            Expense.id.desc(),
        )
    )

    return db.scalars(statement).all()
