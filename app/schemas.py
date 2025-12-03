#SCHEMAS ARE FOR REQUEST AND RESPONSES 
#Schemas define:1.what data we accept (request body) 2. what data we return (response body) 3. how FastAPI validates everything
from pydantic import BaseModel,EmailStr #Pydantic is the heart of FastAPI.;BaseModel → all schemas inherit from this;EmailStr → automatically validates correct email format
#to use emailStr do pip install email-validator
#In fast API we often use a pattern:Base schema → common fields;Create schema → fields needed during creation;Out schema → fields returned to the client
from typing import Optional

class UserBase(BaseModel): 
    email:EmailStr  #The user must provide a valid email.;If the email is malformed → FastAPI automatically returns 422 error.

class UserCreate(UserBase): #This schema inherits from UserBase but adds a password.;Used when registering a user.
    password:str 

class UserOut(UserBase):#This is the schema returned to the client when retrieving user info.;We NEVER return the password. 
    id: int #We include the user ID in the response.
    email: str 
    is_admin:bool
    
    class Config: 
        orm_mode = True
    
class UserLogin(BaseModel): 
    email:EmailStr 
    password:str 

class Token(BaseModel): 
    access_token:str 
    token_type:str 

class DishCreate(BaseModel): 
    name:str 
    description:Optional[str] = None
    price:float 

class DishOut(BaseModel): 
    id:int
    name:str 
    description:Optional[str] = None

    price: float 
    
    class Config:
        from_attributes = True 

class AddonCreate(BaseModel): #This schema is used when admin creates a new addon.;It defines the allowed input for POST requests
    name: str 
    price: float 
    dish_id: int 

class AddonOut(BaseModel): #This schema defines the shape of the response when we return an addon from the database.Why separate schemas?;Create = what client sendsOut = what server returns
    id:int 
    name: str 
    price: float 
    dish_id: int 
    
    class Config: 
        from_attributes = True #This tells FastAPI:"You can take SQLAlchemy objects and convert them directly into Pydantic objects."

class OrderItemCreate(BaseModel):
    dish_id: int
    addon_ids: list[int] = []


class OrderCreate(BaseModel):
    items: list[OrderItemCreate]


class OrderItemResponse(BaseModel):
    id: int
    dish_id: int
    addons: list[int]
    price: float

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    total_price: float
    items: list[OrderItemResponse]

    class Config:
        from_attributes = True

class DishWithAddons(DishOut):
    """Dish info + list of its addons."""
    addons: list[AddonOut] = []

      