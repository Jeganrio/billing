from pydantic import BaseModel, EmailStr
from typing import List, Dict, Optional
from datetime import datetime

class ProductBase(BaseModel):
    id: str
    name: str
    stock: int
    price: float
    tax_percent: float

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    class Config:
        from_attributes = True

class BillItemCreate(BaseModel):
    product_id: str
    quantity: int

class BillCreate(BaseModel):
    customer_email: EmailStr
    items: List[BillItemCreate]
    paid_amount: float
    denominations: Dict[str, int] 

class BillItem(BaseModel):
    product_id: str
    quantity: int
    purchase_price: float
    tax: float
    total: float

    class Config:
        from_attributes = True

class Bill(BaseModel):
    id: int
    customer_email: EmailStr
    total_without_tax: float
    total_with_tax: float
    rounded_total: float
    paid_amount: float
    balance: float
    timestamp: datetime
    available_denominations: Dict[str, int]
    change_denominations: Dict[str, int]
    items: List[BillItem]

    class Config:
        from_attributes = True

class BillList(BaseModel):
    id: int
    timestamp: datetime
    total_with_tax: float