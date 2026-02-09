from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import EmailStr
from .. import crud, schemas
from ..database import get_db
from ..templates_config import templates
import aiosmtplib
from email.message import EmailMessage
import os

router = APIRouter(tags=["bills"])

@router.get("/", response_class=HTMLResponse)
@router.get("/billing", response_class=HTMLResponse)
async def billing_page(request: Request):
    return templates.TemplateResponse("billing.html", {"request": request})

@router.post("/generate_bill")
async def generate_bill(
    background_tasks: BackgroundTasks,
    request: Request,
    customer_email: EmailStr = Form(...),
    paid_amount: float = Form(...),
    count_500: int = Form(0),
    count_100: int = Form(0),
    count_50: int = Form(0),
    count_20: int = Form(0),
    count_10: int = Form(0),
    count_5: int = Form(0),
    count_2: int = Form(0),
    count_1: int = Form(0),
    product_id: List[str] = Form(..., alias="product_id[]"),
    quantity: List[int] = Form(..., alias="quantity[]"),

    db: AsyncSession = Depends(get_db)
):
    # Debug: print what FastAPI actually received
    print("Received product_id:", product_id)
    print("Received quantity:", quantity)

    # Check if we have valid items
    if not product_id or not quantity or len(product_id) != len(quantity):
        # Return friendly error page instead of JSON
        return templates.TemplateResponse(
            "billing.html",
            {
                "request": request,
                "error": "Invalid items. Please add at least one product with Product ID and Quantity."
            },
            status_code=400
        )

    # Create items list
    items = [
        schemas.BillItemCreate(product_id=p.strip(), quantity=q)
        for p, q in zip(product_id, quantity)
        if p.strip()  # skip empty product IDs
    ]

    # Skip if somehow all products are empty after strip
    if not items:
        return templates.TemplateResponse(
            "billing.html",
            {"request": request, "error": "No valid products provided."},
            status_code=400
        )

    denominations = {
        "500": count_500, "100": count_100, "50": count_50, "20": count_20,
        "10": count_10, "5": count_5, "2": count_2, "1": count_1
    }

    bill_data = schemas.BillCreate(
        customer_email=customer_email,
        items=items,
        paid_amount=paid_amount,
        denominations=denominations
    )

    try:
        bill = await crud.create_bill(db, bill_data)
        background_tasks.add_task(send_invoice_email, bill)
        return RedirectResponse(url=f"/bill/{bill.id}", status_code=303)

    except ValueError as ve:
        # Catch "Cannot make exact change" and other validation errors
        return templates.TemplateResponse(
            "billing.html",
            {"request": request, "error": str(ve)},
            status_code=400
        )

    except Exception as e:
        # Catch unexpected errors
        return templates.TemplateResponse(
            "billing.html",
            {"request": request, "error": f"Server error: {str(e)}"},
            status_code=500
        )

@router.get("/purchases", response_class=HTMLResponse)
async def purchases_page(request: Request, email: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    bills = []
    if email:
        bills = await crud.get_bills_by_email(db, email)
    return templates.TemplateResponse("purchases.html", {
        "request": request,
        "bills": bills,
        "email": email
    })

@router.get("/bill/{bill_id}", response_class=HTMLResponse)
async def bill_detail(bill_id: int, request: Request, db: AsyncSession = Depends(get_db)):
    bill = await crud.get_bill(db, bill_id)
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    return templates.TemplateResponse("bill_detail.html", {"request": request, "bill": bill})

async def send_invoice_email(bill: schemas.Bill):
    message = EmailMessage()
    message["From"] = os.getenv("FROM_EMAIL")
    message["To"] = bill.customer_email
    message["Subject"] = f"Invoice for Bill #{bill.id}"
    content = f"""
    Bill ID: {bill.id}
    Date: {bill.timestamp}
    Items:
    """
    for item in bill.items:
        content += f"- {item.product_id}: Qty {item.quantity}, Price {item.purchase_price}, Tax {item.tax}, Total {item.total}\n"
    content += f"""
    Total without Tax: {bill.total_without_tax}
    Total with Tax: {bill.total_with_tax}
    Rounded Total: {bill.rounded_total}
    Paid: {bill.paid_amount}
    Balance: {bill.balance}
    Change Denominations: {bill.change_denominations}
    """
    message.set_content(content)

    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")

    try:
        async with aiosmtplib.SMTP(hostname=smtp_host, port=smtp_port, use_tls=False) as smtp:
            await smtp.starttls()
            await smtp.login(smtp_user, smtp_password)
            await smtp.send_message(message)
    except Exception as e:
        print(f"Email sending failed: {e}")  # log error - do not crash the app