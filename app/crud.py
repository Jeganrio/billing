from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Product, Bill, BillItem
from .schemas import ProductCreate, BillCreate, BillItem, BillList
import math
from typing import List, Dict
from .models import Product, Bill, BillItem

DENOMINATIONS = [500, 100, 50, 20, 10, 5, 2, 1]

async def get_product(db: AsyncSession, product_id: str):
    result = await db.execute(select(Product).filter(Product.id == product_id))
    return result.scalar_one_or_none()

async def get_products(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(select(Product).offset(skip).limit(limit))
    return result.scalars().all()

async def create_product(db: AsyncSession, product: ProductCreate):
    db_product = Product(**product.model_dump())
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product

async def update_product(db: AsyncSession, product_id: str, update_data: dict):
    await db.execute(update(Product).where(Product.id == product_id).values(**update_data))
    await db.commit()

async def delete_product(db: AsyncSession, product_id: str):
    product = await get_product(db, product_id)
    if product:
        await db.delete(product)
        await db.commit()

async def create_bill(db: AsyncSession, bill_data: BillCreate) -> Bill:

    total_without_tax = 0.0
    total_with_tax = 0.0
    for item in bill_data.items:
        product = await get_product(db, item.product_id)
        if not product or product.stock < item.quantity:
            raise ValueError(f"Insufficient stock for product {item.product_id}")
        purchase_price = product.price * item.quantity
        tax = purchase_price * (product.tax_percent / 100)
        total = purchase_price + tax
        total_without_tax += purchase_price
        total_with_tax += total

    rounded_total = math.floor(total_with_tax)
    balance = bill_data.paid_amount - rounded_total
    print("Paid:", bill_data.paid_amount)
    print("Rounded:", rounded_total)
    print("Balance:", balance)
    print("Available:", available)
    if balance < 0:
        raise ValueError("Paid amount insufficient")


    available = {str(d): bill_data.denominations.get(str(d), 0) for d in DENOMINATIONS}
    change = {str(d): 0 for d in DENOMINATIONS}
    remaining = int(balance) 
    for d in DENOMINATIONS:
        count = min(available[str(d)], remaining // d)
        change[str(d)] = count
        remaining -= count * d
    if remaining > 0:
        raise ValueError(
            f"Cannot give ₹{remaining} change. Please enter proper denominations."
        )



    bill = Bill(
        customer_email=bill_data.customer_email,
        total_without_tax=total_without_tax,
        total_with_tax=total_with_tax,
        rounded_total=rounded_total,
        paid_amount=bill_data.paid_amount,
        balance=balance,
        available_denominations=bill_data.denominations,
        change_denominations=change
    )
    

    db.add(bill)
    await db.commit()
    await db.refresh(bill)


    for item in bill_data.items:
        product = await get_product(db, item.product_id)
        purchase_price = product.price * item.quantity
        tax = purchase_price * (product.tax_percent / 100)
        total = purchase_price + tax

        db_item = BillItem(
            bill_id=bill.id,
            product_id=item.product_id,
            quantity=item.quantity,
            purchase_price=purchase_price,
            tax=tax,
            total=total
        )
        db.add(db_item)
        product.stock -= item.quantity

    await db.commit()

    return bill

async def get_bills_by_email(db: AsyncSession, email: str) -> List[BillList]:

    result = await db.execute(select(Bill).filter(Bill.customer_email == email))
    return result.scalars().all()

async def get_bill(db: AsyncSession, bill_id: int) -> Bill:
    result = await db.execute(select(Bill).filter(Bill.id == bill_id))
    bill = result.scalar_one_or_none()
    if bill:
        items_result = await db.execute(select(BillItem).filter(BillItem.bill_id == bill_id))
        bill.items = items_result.scalars().all()  
    return bill