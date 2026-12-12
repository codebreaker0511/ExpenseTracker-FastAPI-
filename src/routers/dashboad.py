from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from src.database import get_db
from src.dependencies.auth import get_current_user_id
from src.models import Category, Expense
from src.schema import CategoryExpenseTotal

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get(
    "/expenses",
    response_model=list[CategoryExpenseTotal],
)
def get_expense_breakdown(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    statement = (
        select(
            Category.id.label("category_id"),
            Category.name.label("category"),
            func.sum(Expense.amount).label("total"),
        )
        .join(
            Category,
            (Expense.category_id == Category.id)
            & (Expense.user_id == Category.user_id),
        )
        .where(Expense.user_id == user_id)
        .group_by(Category.id, Category.name)
        .order_by(func.sum(Expense.amount).desc())
    )

    results = db.execute(statement).all()

    return [
        {
            "category_id": row.category_id,
            "category": row.category,
            "total": row.total,
        }
        for row in results
    ]
