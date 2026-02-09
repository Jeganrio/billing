from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .database import engine, Base
from .routers import products, bills

from .schemas import ProductCreate
import asyncio
 
from .database import engine, Base, async_session, get_db
from .crud import get_products, create_product
from .templates_config import templates

app = FastAPI()


app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Environment(
    loader=FileSystemLoader("app/templates"),
    autoescape=select_autoescape(['html', 'xml'])
)

app.include_router(products.router)
app.include_router(bills.router)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


    async with async_session() as session:  
        async with session.begin():          
            products = await get_products(session)
            if not products:
                print("Seeding initial products...")
                await create_product(session, ProductCreate(id="P001", name="Item1", stock=100, price=10.0, tax_percent=18.0))
                await create_product(session, ProductCreate(id="P002", name="Item2", stock=50, price=20.0, tax_percent=12.0))
                print("Seeding complete.")