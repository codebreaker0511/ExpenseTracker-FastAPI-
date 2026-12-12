from fastapi import FastAPI

from src.routers import (
    categories,
    expenses,
    incomes,
    dashboard,
)

app = FastAPI(
    title="Expense Tracker API",
    description="Personal expense and income tracking API",
    version="1.0.0",
)

app.include_router(categories.router)
app.include_router(expenses.router)
app.include_router(incomes.router)
app.include_router(dashboard.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
