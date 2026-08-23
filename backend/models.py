from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), unique=True, index=True)
    password = Column(String(255))

    expenses = relationship(
        "Expense",
        back_populates="owner"
    )

    budget = relationship(
        "Budget",
        back_populates="owner",
        uselist=False
    )


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100))
    amount = Column(Float)
    category = Column(String(100))

    owner_id = Column(Integer, ForeignKey("users.id"))

    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship(
        "User",
        back_populates="expenses"
    )

class Budget(Base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)

    monthly_budget = Column(Float, nullable=False)

    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True
    )

    owner = relationship(
    "User",
    back_populates="budget"
)

