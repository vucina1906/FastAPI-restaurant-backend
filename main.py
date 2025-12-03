from fastapi import FastAPI 
from app.database import Base,engine #We import:engine → DB connection;Base → all ORM models will register under Base
from app import models
from app.routers import auth,users,dishes,addons,orders #Import our auth router module
from fastapi.middleware.cors import CORSMiddleware

#Create database tables
Base.metadata.create_all(bind=engine) #This line: Checks all ORM models (we will write them soon);Creates tables if they don't exist

app = FastAPI(title='FastFood API') 

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#Include routers 
app.include_router(auth.router) #Registers all routes from auth.router on the FastAPI app.;Now /auth/register is a live endpoint.
app.include_router(users.router)
app.include_router(dishes.router)
app.include_router(addons.router)
app.include_router(orders.router)

@app.get('/') 
def read_root(): 
    return {"message":"Welcome to FastFood API"}



