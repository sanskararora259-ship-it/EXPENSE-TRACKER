from sqlalchemy.orm import Session
from fastapi import HTTPException
from sqlalchemy import func 
from datetime import datetime
from sqlalchemy import extract
from models import Expense, Budget
from datetime import datetime
import calendar

import models
import schemas

from auth import hash_password, verify_password


# =====================================
# USER FUNCTIONS
# =====================================

def create_user(db: Session, user: schemas.UserCreate):

    existing_user = (
        db.query(models.User)
        .filter(models.User.email == user.email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = models.User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def authenticate_user(
    db: Session,
    email: str,
    password: str
):

    user = (
        db.query(models.User)
        .filter(models.User.email == email)
        .first()
    )

    if not user:
        return None

    if not verify_password(
        password,
        user.password
    ):
        return None

    return user


# =====================================
# EXPENSE FUNCTIONS
# =====================================

def create_expense(
    db: Session,
    expense: schemas.ExpenseCreate,
    owner_id: int
):

    new_expense = models.Expense(
        title=expense.title,
        amount=expense.amount,
        category=expense.category,
        owner_id=owner_id
    )

    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)

    return new_expense


from sqlalchemy import desc, asc

def get_expenses(
    db: Session,
    owner_id: int,
    page: int = 1,
    limit: int = 10,
    sort: str = "id_asc"
):

    skip = (page - 1) * limit

    query = (
        db.query(models.Expense)
        .filter(models.Expense.owner_id == owner_id)
    )

    # Sorting
    if sort == "amount_asc":
        query = query.order_by(asc(models.Expense.amount))

    elif sort == "amount_desc":
        query = query.order_by(desc(models.Expense.amount))

    elif sort == "title_asc":
        query = query.order_by(asc(models.Expense.title))

    elif sort == "title_desc":
        query = query.order_by(desc(models.Expense.title))

    else:
        query = query.order_by(asc(models.Expense.id))

    return (
        query
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_expense(
    db: Session,
    expense_id: int,
    expense: schemas.ExpenseUpdate,
    owner_id: int
):

    db_expense = (
        db.query(models.Expense)
        .filter(
            models.Expense.id == expense_id,
            models.Expense.owner_id == owner_id
        )
        .first()
    )

    if db_expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    db_expense.title = expense.title
    db_expense.amount = expense.amount
    db_expense.category = expense.category

    db.commit()
    db.refresh(db_expense)

    return db_expense

def delete_expense(
    db: Session,
    expense_id: int,
    owner_id: int
):

    expense = (
        db.query(models.Expense)
        .filter(
            models.Expense.id == expense_id,
            models.Expense.owner_id == owner_id
        )
        .first()
    )

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    db.delete(expense)
    db.commit()

    return {
        "message": "Expense deleted successfully"
    }

def get_dashboard(db: Session, owner_id: int):

    # Get all expenses for the user
    expenses = (
        db.query(models.Expense)
        .filter(models.Expense.owner_id == owner_id)
        .all()
    )

    # ---------------------------------
    # EXPENSE STATISTICS
    # ---------------------------------

    if expenses:
        total_expenses = sum(exp.amount for exp in expenses)
        total_transactions = len(expenses)
        highest_expense = max(exp.amount for exp in expenses)
        lowest_expense = min(exp.amount for exp in expenses)

        category_data = (
            db.query(
                models.Expense.category,
                func.sum(models.Expense.amount)
            )
            .filter(models.Expense.owner_id == owner_id)
            .group_by(models.Expense.category)
            .all()
        )

        category_wise = {
            category: float(amount)
            for category, amount in category_data
        }

    else:
        total_expenses = 0
        total_transactions = 0
        highest_expense = 0
        lowest_expense = 0
        category_wise = {}

    # ---------------------------------
    # BUDGET INFORMATION
    # ---------------------------------

    budget = (
        db.query(Budget)
        .filter(Budget.owner_id == owner_id)
        .first()
    )

    if budget:

        # Current month and year
        now = datetime.now()
        current_month = now.month
        current_year = now.year

        # Current month's expenses only
        monthly_spent = db.query(
            func.sum(models.Expense.amount)
        ).filter(
            models.Expense.owner_id == owner_id,
            func.month(models.Expense.created_at) == current_month,
            func.year(models.Expense.created_at) == current_year
        ).scalar()

        if monthly_spent is None:
            monthly_spent = 0

        budget_remaining = (
            budget.monthly_budget - monthly_spent
        )

        if budget.monthly_budget > 0:
            budget_percentage_used = (
                monthly_spent / budget.monthly_budget
            ) * 100
        else:
            budget_percentage_used = 0

        if budget_percentage_used >= 100:
            budget_status = "Over Budget"
        elif budget_percentage_used >= 80:
            budget_status = "Near Limit"
        else:
            budget_status = "Within Budget"

        monthly_budget = budget.monthly_budget

    else:

        monthly_budget = None
        budget_remaining = None
        budget_percentage_used = None
        budget_status = None

    # ---------------------------------
    # FINAL DASHBOARD RESPONSE
    # ---------------------------------

    return {
        "total_expenses": total_expenses,
        "total_transactions": total_transactions,
        "highest_expense": highest_expense,
        "lowest_expense": lowest_expense,
        "category_wise": category_wise,

        "monthly_budget": monthly_budget,
        "budget_remaining": budget_remaining,
        "budget_percentage_used": budget_percentage_used,
        "budget_status": budget_status
    }
def search_expenses(
    db: Session,
    owner_id: int,
    title: str
):

    return (
        db.query(models.Expense)
        .filter(
            models.Expense.owner_id == owner_id,
            models.Expense.title.ilike(f"%{title}%")
        )
        .all()
    )
from datetime import datetime,timedelta

def filter_expenses(
    db: Session,
    owner_id: int,
    category: str = None,
    min_amount: float = None,
    max_amount: float = None,
    start_date: str = None,
    end_date: str = None
):

    query = (
        db.query(models.Expense)
        .filter(models.Expense.owner_id == owner_id)
    )

    if category:
        query = query.filter(
            models.Expense.category.ilike(f"%{category}%")
        )

    if min_amount is not None:
        query = query.filter(
            models.Expense.amount >= min_amount
        )

    if max_amount is not None:
        query = query.filter(
            models.Expense.amount <= max_amount
        )

    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(
            models.Expense.created_at >= start
        )

    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(
            models.Expense.created_at < end
        )

    return query.all()


def get_monthly_report(
    db: Session,
    owner_id: int
):

    now = datetime.now()

    month = now.month
    year = now.year

    expenses = (
        db.query(models.Expense)
        .filter(
            models.Expense.owner_id == owner_id,
            func.month(models.Expense.created_at) == month,
            func.year(models.Expense.created_at) == year
        )
        .all()
    )

    if not expenses:
        return {
            "month": now.strftime("%B"),
            "year": year,
            "total_expenses": 0,
            "total_transactions": 0,
            "highest_expense": 0,
            "lowest_expense": 0,
            "average_expense": 0,
            "category_wise": {}
        }

    total = sum(exp.amount for exp in expenses)

    highest = max(exp.amount for exp in expenses)

    lowest = min(exp.amount for exp in expenses)

    average = total / len(expenses)

    category_data = (
        db.query(
            models.Expense.category,
            func.sum(models.Expense.amount)
        )
        .filter(
            models.Expense.owner_id == owner_id,
            func.month(models.Expense.created_at) == month,
            func.year(models.Expense.created_at) == year
        )
        .group_by(models.Expense.category)
        .all()
    )

    category_wise = {
        category: float(amount)
        for category, amount in category_data
    }

    return {
        "month": now.strftime("%B"),
        "year": year,
        "total_expenses": total,
        "total_transactions": len(expenses),
        "highest_expense": highest,
        "lowest_expense": lowest,
        "average_expense": average,
        "category_wise": category_wise
    }

from sqlalchemy import extract

def monthly_analytics(
    db: Session,
    owner_id: int,
    year: int,
    month: int
):
    print("USING NEW MONTHLY ANALYTICS")

    expenses = (
        db.query(models.Expense)
        .filter(
            models.Expense.owner_id == owner_id,
            extract("year", models.Expense.created_at) == year,
            extract("month", models.Expense.created_at) == month
        )
        .all()
    )

    # No expenses for this month
    if not expenses:
        return {
            "month": f"{year}-{month:02d}",
            "year": year,
            "total_expenses": 0,
            "total_transactions": 0,
            "highest_expense": 0,
            "lowest_expense": 0,
            "average_expense": 0,
            "category_wise": {}
        }

    total_expenses = sum(exp.amount for exp in expenses)
    total_transactions = len(expenses)

    highest_expense = max(
        exp.amount for exp in expenses
    )

    lowest_expense = min(
        exp.amount for exp in expenses
    )

    average_expense = (
        total_expenses / total_transactions
    )

    category_data = (
        db.query(
            models.Expense.category,
            func.sum(models.Expense.amount)
        )
        .filter(
            models.Expense.owner_id == owner_id,
            extract("year", models.Expense.created_at) == year,
            extract("month", models.Expense.created_at) == month
        )
        .group_by(models.Expense.category)
        .all()
    )

    category_wise = {
        category: float(amount)
        for category, amount in category_data
    }

    return {
        "month": f"{year}-{month:02d}",
        "year": year,
        "total_expenses": total_expenses,
        "total_transactions": total_transactions,
        "highest_expense": highest_expense,
        "lowest_expense": lowest_expense,
        "average_expense": average_expense,
        "category_wise": category_wise
    }

def category_analytics(
    db: Session,
    owner_id: int
):

    result = (
        db.query(
            models.Expense.category,
            func.sum(models.Expense.amount).label("total")
        )
        .filter(models.Expense.owner_id == owner_id)
        .group_by(models.Expense.category)
        .all()
    )

    return [
        {
            "category": row.category,
            "total": float(row.total)
        }
        for row in result
    ]
def monthly_trend(
    db: Session,
    owner_id: int,
    year: int
):

    result = (
        db.query(
            extract("month", models.Expense.created_at).label("month"),
            func.sum(models.Expense.amount).label("total")
        )
        .filter(
            models.Expense.owner_id == owner_id,
            extract("year", models.Expense.created_at) == year
        )
        .group_by(extract("month", models.Expense.created_at))
        .all()
    )

    monthly_data = {int(row.month): float(row.total) for row in result}

    trend = []

    for month in range(1, 13):
        trend.append({
            "month": calendar.month_name[month],
            "total": monthly_data.get(month, 0)
        })

    return trend

def top_expenses(
    db: Session,
    owner_id: int,
    limit: int = 5
):

    return (
        db.query(models.Expense)
        .filter(models.Expense.owner_id == owner_id)
        .order_by(models.Expense.amount.desc())
        .limit(limit)
        .all()
    )
def category_percentage(db: Session, owner_id: int):

    data = (
        db.query(
            models.Expense.category,
            func.sum(models.Expense.amount)
        )
        .filter(models.Expense.owner_id == owner_id)
        .group_by(models.Expense.category)
        .all()
    )

    total = sum(amount for _, amount in data)

    result = []

    for category, amount in data:

        percentage = 0

        if total > 0:
            percentage = round((amount / total) * 100, 2)

        result.append({
            "category": category,
            "total": amount,
            "percentage": percentage
        })

    return result
from models import Budget
from schemas import BudgetCreate

def create_budget(db, budget: BudgetCreate, user_id: int):
    existing_budget = db.query(Budget).filter(Budget.owner_id == user_id).first()

    if existing_budget:
        return None

    new_budget = Budget(
        monthly_budget=budget.monthly_budget,
        owner_id=user_id
    )

    db.add(new_budget)
    db.commit()
    db.refresh(new_budget)

    return new_budget


def get_budget(db, user_id: int):
    return db.query(Budget).filter(Budget.owner_id == user_id).first()

def update_budget(db, budget: BudgetCreate, user_id: int):
    existing_budget = db.query(Budget).filter(Budget.owner_id == user_id).first()

    if not existing_budget:
        return None

    existing_budget.monthly_budget = budget.monthly_budget

    db.commit()
    db.refresh(existing_budget)

    return existing_budget

def delete_budget(db, user_id: int):
    budget = db.query(Budget).filter(Budget.owner_id == user_id).first()

    if not budget:
        return None

    db.delete(budget)
    db.commit()

    return True
def get_budget_summary(db, user_id: int):

    # Get user's budget
    budget = db.query(Budget).filter(
        Budget.owner_id == user_id
    ).first()

    if not budget:
        return None

    # Current month and year
    now = datetime.now()
    current_month = now.month
    current_year = now.year

    # Get total expenses for the current month
    total_spent = db.query(
        func.sum(models.Expense.amount)
    ).filter(
        models.Expense.owner_id == user_id,
        func.month(models.Expense.created_at) == current_month,
        func.year(models.Expense.created_at) == current_year
    ).scalar()

    # No expenses this month
    if total_spent is None:
        total_spent = 0

    # Remaining budget
    remaining = budget.monthly_budget - total_spent

    # Percentage used
    if budget.monthly_budget > 0:
        percentage_used = (
            total_spent / budget.monthly_budget
        ) * 100
    else:
        percentage_used = 0

    # Budget status
    if percentage_used >= 100:
        status = "Over Budget"
    elif percentage_used >= 80:
        status = "Near Limit"
    else:
        status = "Within Budget"

    return {
        "monthly_budget": budget.monthly_budget,
        "total_spent": total_spent,
        "remaining": remaining,
        "percentage_used": percentage_used,
        "status": status
    }

def generate_ai_insights(
    db: Session,
    owner_id: int,
    year: int,
    month: int
):

    from datetime import date

    # ---------------------------------
    # CURRENT MONTH EXPENSES
    # ---------------------------------

    current_expenses = (
        db.query(models.Expense)
        .filter(
            models.Expense.owner_id == owner_id,
            extract("year", models.Expense.created_at) == year,
            extract("month", models.Expense.created_at) == month
        )
        .all()
    )

    # ---------------------------------
    # PREVIOUS MONTH
    # ---------------------------------

    if month == 1:
        previous_year = year - 1
        previous_month = 12
    else:
        previous_year = year
        previous_month = month - 1

    previous_expenses = (
        db.query(models.Expense)
        .filter(
            models.Expense.owner_id == owner_id,
            extract("year", models.Expense.created_at) == previous_year,
            extract("month", models.Expense.created_at) == previous_month
        )
        .all()
    )

    # ---------------------------------
    # TOTAL SPENDING
    # ---------------------------------

    total_spent = sum(
        float(exp.amount)
        for exp in current_expenses
    )

    previous_month_spent = sum(
        float(exp.amount)
        for exp in previous_expenses
    )

    # ---------------------------------
    # SPENDING CHANGE
    # ---------------------------------

    if previous_month_spent > 0:

        spending_change_percentage = (
            (total_spent - previous_month_spent)
            / previous_month_spent
        ) * 100

    else:

        spending_change_percentage = 0

    # ---------------------------------
    # NO EXPENSES
    # ---------------------------------

    if not current_expenses:

        return {
            "summary": f"No expenses were recorded for {year}-{month:02d}.",
            "month": f"{year}-{month:02d}",
            "total_spent": 0,
            "previous_month_spent": previous_month_spent,
            "spending_change_percentage": 0,
            "highest_category": "None",
            "highest_category_percentage": 0,
            "insights": [
                f"No expenses were recorded for {year}-{month:02d}."
            ],
            "recommendations": [
                "Start recording your expenses to receive personalized insights."
            ]
        }

    # ---------------------------------
    # CATEGORY ANALYSIS
    # ---------------------------------

    category_totals = {}

    for expense in current_expenses:

        category = expense.category

        if category not in category_totals:
            category_totals[category] = 0

        category_totals[category] += float(expense.amount)

    highest_category = max(
        category_totals,
        key=category_totals.get
    )

    highest_category_amount = category_totals[
        highest_category
    ]

    highest_category_percentage = (
        highest_category_amount / total_spent
    ) * 100

    # ---------------------------------
    # INSIGHTS
    # ---------------------------------

    insights = []
    recommendations = []

    insights.append(
        f"You spent ₹{total_spent:.2f} in {year}-{month:02d}."
    )

    insights.append(
        f"{highest_category} was your highest spending category "
        f"with ₹{highest_category_amount:.2f}."
    )

    insights.append(
        f"{highest_category} accounted for "
        f"{highest_category_percentage:.2f}% "
        "of your total spending."
    )

    # ---------------------------------
    # MONTH COMPARISON
    # ---------------------------------

    if previous_month_spent > 0:

        if spending_change_percentage > 0:

            insights.append(
                f"Your spending increased by "
                f"{spending_change_percentage:.2f}% "
                "compared with the previous month."
            )

            recommendations.append(
                "Review your largest spending categories "
                "and look for unnecessary expenses."
            )

        elif spending_change_percentage < 0:

            insights.append(
                f"Your spending decreased by "
                f"{abs(spending_change_percentage):.2f}% "
                "compared with the previous month."
            )

            recommendations.append(
                "Good job controlling your spending. "
                "Continue maintaining this trend."
            )

        else:

            insights.append(
                "Your spending is almost unchanged "
                "compared with the previous month."
            )

    else:

        insights.append(
            "There is not enough previous-month data "
            "for a meaningful spending comparison."
        )

    # ---------------------------------
    # BUDGET ANALYSIS
    # ---------------------------------

    budget = (
        db.query(models.Budget)
        .filter(
            models.Budget.owner_id == owner_id
        )
        .first()
    )

    if budget and float(budget.monthly_budget) > 0:

        monthly_budget = float(
            budget.monthly_budget
        )

        percentage_used = (
            total_spent / monthly_budget
        ) * 100

        remaining = monthly_budget - total_spent

        if percentage_used >= 100:

            insights.append(
                f"You have used {percentage_used:.2f}% "
                "of your monthly budget."
            )

            recommendations.append(
                "Your spending has exceeded the budget. "
                "Reduce non-essential expenses."
            )

        elif percentage_used >= 80:

            insights.append(
                f"You have used {percentage_used:.2f}% "
                "of your monthly budget."
            )

            recommendations.append(
                f"Only ₹{remaining:.2f} remains in your budget. "
                "Be careful with additional spending."
            )

        else:

            insights.append(
                f"You have used {percentage_used:.2f}% "
                "of your monthly budget."
            )

            recommendations.append(
                f"₹{remaining:.2f} remains available "
                "in your monthly budget."
            )

    else:

        recommendations.append(
            "Set a monthly budget to receive "
            "budget-based recommendations."
        )

    # ---------------------------------
    # CATEGORY RECOMMENDATION
    # ---------------------------------

    if highest_category_percentage >= 50:

        recommendations.append(
            f"{highest_category} represents more than half "
            "of your spending. Consider reducing this category."
        )

    elif highest_category_percentage >= 30:

        recommendations.append(
            f"{highest_category} is a major part of your spending. "
            "Keep an eye on this category."
        )

    # ---------------------------------
    # RETURN
    # ---------------------------------

    summary = (
    f"You spent ₹{total_spent:.2f} in {year}-{month:02d}. "
    f"Your highest spending category was {highest_category}, "
    f"accounting for {highest_category_percentage:.2f}% "
    f"of your total spending."
)

    return {
        "summary": summary,
        "month": f"{year}-{month:02d}",
        "total_spent": total_spent,
        "previous_month_spent": previous_month_spent,
        "spending_change_percentage": spending_change_percentage,
        "highest_category": highest_category,
        "highest_category_percentage": highest_category_percentage,
        "insights": insights,
        "recommendations": recommendations
    }