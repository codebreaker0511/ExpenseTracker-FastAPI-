from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.database import get_db
from src.dependencies.auth import get_current_user_id
from src.models import Category
from src.schema import CategoryCreate, CategoryRead

router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
)


@router.post(
    "/",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    category = Category(
        user_id=user_id,
        name=payload.name,
    )

    db.add(category)

    try:
        db.commit()
        db.refresh(category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Category already exists",
        )

    return category


@router.get("/", response_model=list[CategoryRead])
def get_categories(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    statement = (
        select(Category)
        .where(Category.user_id == user_id)
        .order_by(Category.name)
    )

    return db.scalars(statement).all()
