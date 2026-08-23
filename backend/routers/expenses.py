from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from fastapi.responses import FileResponse
import tempfile
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import csv
from io import StringIO
from fastapi.responses import StreamingResponse
from fastapi import UploadFile, File
import crud
import schemas
import models


from database import get_db
from auth import get_current_user

router = APIRouter()


# -------------------------
# CREATE EXPENSE
# -------------------------
@router.post(
    "/expenses",
    response_model=schemas.ExpenseResponse
)
def create_expense(
    expense: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_expense(
        db=db,
        expense=expense,
        owner_id=current_user.id
    )

@router.get("/expenses/export")
def export_expenses(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    expenses = crud.get_expenses(
        db=db,
        owner_id=current_user.id,
        page=1,
        limit=100000,
        sort="id_asc"
    )

    output = StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Title",
        "Amount",
        "Category",
        "Created At"
    ])

    for expense in expenses:
        writer.writerow([
            expense.id,
            expense.title,
            expense.amount,
            expense.category,
            expense.created_at
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=expenses.csv"
        }
    )
@router.get("/expenses/export/pdf")
def export_pdf(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    expenses = crud.get_expenses(
        db=db,
        owner_id=current_user.id,
        page=1,
        limit=100000,
        sort="id_asc"
    )

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")

    doc = SimpleDocTemplate(temp.name)

    data = [["ID", "Title", "Amount", "Category", "Created At"]]

    for expense in expenses:
        data.append([
            expense.id,
            expense.title,
            expense.amount,
            expense.category,
            str(expense.created_at)
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
    ]))

    doc.build([table])

    return FileResponse(
        temp.name,
        media_type="application/pdf",
        filename="expenses_report.pdf"
    )

@router.post("/expenses/import")
async def import_expenses(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    contents = await file.read()

    csv_data = contents.decode("utf-8")

    reader = csv.DictReader(StringIO(csv_data))

    count = 0

    for row in reader:

        expense = schemas.ExpenseCreate(
            title=row["Title"],
            amount=float(row["Amount"]),
            category=row["Category"]
        )

        crud.create_expense(
            db=db,
            expense=expense,
            owner_id=current_user.id
        )

        count += 1

    return {
        "message": f"{count} expenses imported successfully"
    }


# -------------------------
# GET ALL EXPENSES (Pagination)
# -------------------------



# -------------------------
# SEARCH EXPENSES
# -------------------------
@router.get(
    "/expenses/search",
    response_model=list[schemas.ExpenseResponse]
)
def search_expenses(
    title: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.search_expenses(
        db=db,
        owner_id=current_user.id,
        title=title
    )


# -------------------------
# FILTER EXPENSES
# -------------------------
@router.get(
    "/expenses/filter",
    response_model=list[schemas.ExpenseResponse]
)
def filter_expenses(
    category: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    return crud.filter_expenses(
        db=db,
        owner_id=current_user.id,
        category=category,
        min_amount=min_amount,
        max_amount=max_amount,
        start_date=start_date,
        end_date=end_date
    )

# -------------------------
# DASHBOARD
# -------------------------
@router.get(
    "/dashboard",
    response_model=schemas.DashboardResponse
)
def dashboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.get_dashboard(
        db=db,
        owner_id=current_user.id
    )



# -------------------------
# GET SINGLE EXPENSE
# -------------------------
@router.get(
    "/expenses",
    response_model=list[schemas.ExpenseResponse]
)
def read_expenses(
    page: int = 1,
    limit: int = 10,
    sort: str = "id_asc",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    return crud.get_expenses(
        db=db,
        owner_id=current_user.id,
        page=page,
        limit=limit,
        sort=sort
    )

# -------------------------
# UPDATE EXPENSE
# -------------------------
@router.put(
    "/expenses/{expense_id}",
    response_model=schemas.ExpenseResponse
)
def update_expense(
    expense_id: int,
    expense: schemas.ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.update_expense(
        db=db,
        expense_id=expense_id,
        expense=expense,
        owner_id=current_user.id
    )


# -------------------------
# DELETE EXPENSE
# -------------------------
@router.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.delete_expense(
        db=db,
        expense_id=expense_id,
        owner_id=current_user.id
    )

@router.get(
    "/expenses/{expense_id}",
    response_model=schemas.ExpenseResponse
)
def read_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    return crud.get_expense(
        db=db,
        expense_id=expense_id,
        owner_id=current_user.id
    )

