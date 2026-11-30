from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
import models

from routers import users, expenses, analytics
from routers import budget

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Expense Tracker API"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "https://expense-tracker-frontend-hpg0.onrender.com"
],
allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(users.router)
app.include_router(expenses.router)
app.include_router(analytics.router)
app.include_router(budget.router)


@app.get("/")
def home():
    return {
        "message": "Expense Tracker API Running 🚀"
    }
