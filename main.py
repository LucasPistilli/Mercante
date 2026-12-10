from fastapi import FastAPI

from passlib.context import CryptContext
from dotenv import load_dotenv
import os

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

app = FastAPI()

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# python -m uvicorn main:app --reload 

from auth_routes import auth_router
from address_routes import address_router
from orders_routes import orders_router
from product_routes import product_router
from store_routes import store_router
from assements_routes import assements_router

app.include_router(auth_router)
app.include_router(address_router)
app.include_router(orders_router)
app.include_router(product_router)
app.include_router(store_router)
app.include_router(assements_router)

