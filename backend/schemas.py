from pydantic import BaseModel


class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str

class ExpenseCreate(BaseModel):
    title: str
    amount: float
    category: str

class ExpenseUpdate(BaseModel):
    title: str
    amount: float
    category: str


class ExpenseResponse(BaseModel):
    id: int
    title: str
    amount: float
    category: str
    owner_id: int

    class Config:
        from_attributes = True

class ExpenseUpdate(BaseModel):
    title: str
    amount: float
    category: str

class DashboardResponse(BaseModel):
    total_expenses: float
    total_transactions: int
    highest_expense: float
    lowest_expense: float
    category_wise: dict[str, float]

    monthly_budget: float | None = None
    budget_remaining: float | None = None
    budget_percentage_used: float | None = None
    budget_status: str | None = None

class MonthlyReportResponse(BaseModel):
    month: str
    year: int
    total_expenses: float
    total_transactions: int
    highest_expense: float
    lowest_expense: float
    average_expense: float
    category_wise: dict[str, float]

class MonthlyAnalyticsResponse(BaseModel):
    month: str
    total_expenses: float
    total_transactions: int

    class Config:
        from_attributes = True

class CategoryAnalytics(BaseModel):
    category: str
    total: float

    class Config:
        from_attributes = True

class MonthlyTrendResponse(BaseModel):
    month: str
    total: float

    class Config:
        from_attributes = True

class TopExpenseResponse(BaseModel):
    id: int
    title: str
    amount: float
    category: str

    class Config:
        from_attributes = True

class CategoryPercentageResponse(BaseModel):
    category: str
    total: float
    percentage: float

class BudgetBase(BaseModel):
    monthly_budget: float


class BudgetCreate(BudgetBase):
    pass


class BudgetUpdate(BudgetBase):
    pass


class BudgetResponse(BudgetBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True

class BudgetSummaryResponse(BaseModel):
    monthly_budget: float
    total_spent: float
    remaining: float
    percentage_used: float
    status: str

class AIInsightsResponse(BaseModel):
    summary: str
    month: str
    total_spent: float
    previous_month_spent: float
    spending_change_percentage: float
    highest_category: str
    highest_category_percentage: float
    insights: list[str]
    recommendations: list[str]