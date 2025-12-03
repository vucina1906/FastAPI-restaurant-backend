from sqlalchemy import create_engine #The engine is responsible for talking to the database.Think of the engine as the connection manager.
from sqlalchemy.orm import sessionmaker,declarative_base #sessionmaker creates a class that will create database sessions.is a factory that gives us a Base class, which all our ORM models will inherit from
from sqlalchemy.orm import Session #type hint for SQLAlchemy session
from typing import Generator #type hint because get_db is a generator function (uses yield)

SQLALCHEMY_DATABASE_URL = "sqlite:///./fastfood.db" #The format:"sqlite:///./fastfood.db" means: sqlite file named fastfood.db ;in the project root directory (./)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread":False}
) #The engine connects SQLAlchemy to our database. connect_args={"check_same_thread": False} is REQUIRED for SQLite in FastAPI because: SQLite, by default, doesn’t allow multiple threads to use it.FastAPI uses async and multithreading.This flag tells SQLite “It’s fine, allow this.”

#Create a SessionLocal class 
SessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine) #This creates a class, not a session yet. autocommit=False → we manually commit transactions. autoflush=False → only flush when needed. bind=engine → link the session to our engine. Every time an endpoint needs DB access, we will use: db=SessionLocal()

#Base class for models 
Base = declarative_base()

def get_db() -> Generator[Session,None,None]: #FastAPI uses this function as a dependency;It returns a database session object that routes can use;The type Generator[Session, None, None] just says:;“This function yields a Session and then nothing else.”
    db = SessionLocal() #We create a new DB session using the SessionLocal class we defined earlier.
    try: 
        yield db #FastAPI will inject this db into path operations that depend on get_db.
    finally: 
        db.close()#After the request is done, finally block runs and closes the DB connection properly