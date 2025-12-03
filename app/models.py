#ORM MODELS ARE FOR DATABASE
from sqlalchemy import Column,Integer,String,Boolean,Float,ForeignKey #SQLAlchemy ORM represents table columns with Python objects.;Column → defines a column in a table;Integer → SQL integer;String → SQL variable-length string
from app.database import Base #All SQLAlchemy models must inherit from Base, because:;It registers the model with SQLAlchemy;It allows SQLAlchemy to create database tables (Base.metadata.create_all(bind=engine))
from sqlalchemy.orm import relationship

class User(Base): #We create a Python class that represents a table in the DB.;This is how SQLAlchemy ORM works:;Each class = one table;Each attribute = one column
    __tablename__ = "users" 
    
    id = Column(Integer,primary_key=True,index=True) 
    email = Column(String,unique=True,index=True,nullable=False) 
    password = Column(String,nullable=False) 
    is_admin = Column(Boolean,default=False)
    
class Dish(Base): 
    __tablename__= "dishes" 
    id = Column(Integer,primary_key=True,index=True) 
    name = Column(String,nullable=False,unique=True) 
    description = Column (String) 
    price = Column(Float, nullable=False) 
    #Only admins can create dishes 
    created_by = Column(Integer,ForeignKey("users.id")) 

class Addon(Base):
    __tablename__ = "addons"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    price = Column(Float, nullable=False)
    dish_id = Column(Integer, ForeignKey("dishes.id"))

class Order(Base): 
    __tablename__="orders"
    
    id=Column(Integer,primary_key=True,index=True) 
    user_id=Column(Integer,ForeignKey("users.id")) 
    total_price=Column(Float,default=0)
    
    items=relationship("OrderItem",back_populates="order",cascade="all, delete")
    
class OrderItem(Base): 
    __tablename__="order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    dish_id = Column(Integer, ForeignKey("dishes.id"))
    addons = Column(String)  # JSON list of addon IDs
    price = Column(Float)

    order = relationship("Order", back_populates="items")
    dish = relationship("Dish")
    
