from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.sql import func
from .database import Base

class Product(Base):
    __tablename__ = "products"
    id = Column(String, primary_key=True, index=True) 
    name = Column(String, index=True)
    stock = Column(Integer)
    price = Column(Float)
    tax_percent = Column(Float)

class Bill(Base):
    __tablename__ = "bills"
    id = Column(Integer, primary_key=True, index=True)
    customer_email = Column(String)
    total_without_tax = Column(Float)
    total_with_tax = Column(Float)
    rounded_total = Column(Float)
    paid_amount = Column(Float)
    balance = Column(Float)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    available_denominations = Column(JSON)  
    change_denominations = Column(JSON) 

class BillItem(Base):
    __tablename__ = "bill_items"
    id = Column(Integer, primary_key=True, index=True)
    bill_id = Column(Integer, ForeignKey("bills.id"))
    product_id = Column(String, ForeignKey("products.id"))
    quantity = Column(Integer)
    purchase_price = Column(Float)
    tax = Column(Float)
    total = Column(Float)