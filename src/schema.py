from datetime import date, datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)
from typing_extensions import Annotated

CategoryName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=50,
    ),
]

ExpenseTitle = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=100,
    ),
]

class CategoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: CategoryName

class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime

class ExpenseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: ExpenseTitle
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )
    category_id: int = Field(gt=0)
    expense_date: date


class ExpenseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    amount: Decimal
    category_id: int
    expense_date: date
    created_at: datetime

class IncomeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )
    income_date: date


class IncomeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    amount: Decimal
    income_date: date
    created_at: datetime
