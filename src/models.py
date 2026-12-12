
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Text,
    Date,
    DateTime,
    Numeric,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    UniqueConstraint,
    CheckConstraint,
    Index,
    func,
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    email: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "name",
            "type",
            name="categories_uniqueness"
        ),
        UniqueConstraint(
            "id",
            "user_id",
            "type",
            name="categories_id_user_type_key"
        ),
        CheckConstraint(
            "length(btrim(name)) > 0",
            name="categories_name"
        ),
        CheckConstraint(
            "type IN ('income', 'expense')",
            name="type_chck"
        ),
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    category_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    transaction_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["category_id", "user_id", "type"],
            ["categories.id", "categories.user_id", "categories.type"],
            name="transactions_category_fk"
        ),
        CheckConstraint(
            "length(btrim(title)) > 0",
            name="transactions_title_not_blank"
        ),
        CheckConstraint(
            "amount > 0",
            name="transactions_amount_positive"
        ),
        CheckConstraint(
            "type IN ('income', 'expense')",
            name="transactions_type_valid"
        ),
        Index(
            "transactions_user_date_idx",
            "user_id",
            "transaction_date",
            "id"
        ),
    )
