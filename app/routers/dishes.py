from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import DishCreate, DishOut,DishWithAddons
from app.routers.auth import admin_required, get_current_user

router = APIRouter(
    prefix="/dishes", #All routes in this file will be under /dishes.
    tags = ["Dishes"] #In Swagger UI, these endpoints appear under the Dishes tag.
)
@router.post("/",response_model=DishOut) #This is a POST request.;It goes to: /dishes/;The server will respond with a JSON matching DishOut schema.
def create_dish(
    dish:DishCreate, #FastAPI will;Read JSON body;Validate it against DishCreate schema;Give us a Python object with .name, .description, .price
    db:Session=Depends(get_db), #FastAPI calls get_db();Gives us a SQLAlchemy session (db);You use it to:;query dishes;create dishes;commit changes
    current_user=Depends(admin_required)#FastAPI calls admin_required();That function:;checks JWT;checks if user exists;checks if user.is_admin == True
): 
    #Only admin gets here 
    existing = db.query(models.Dish).filter(models.Dish.name==dish.name).first()
    if existing: 
        raise HTTPException(status_code=400,detail="Dish already exists") 
    
    new_dish = models.Dish( #Build a Dish model instance.
        name=dish.name,
        description=dish.description,
        price=dish.price,
        created_by=current_user.id   #stores admin's user ID 
    )
    db.add(new_dish) 
    db.commit() 
    db.refresh(new_dish) 
    
    return new_dish 

@router.get("/",response_model=list[DishOut]) #LIST DISHES ENDPOINT;GET /dishes/
def list_dishes(db:Session=Depends(get_db)): #Only needs database session;No authentication required — anyone can see available dishes.
    return db.query(models.Dish).all() #Returns a list of all dishes.;FastAPI converts each Dish model → DishOut schema → JSON.

@router.get("/",response_model=list[DishWithAddons])
def get_all_dishes(db:Session=Depends(get_db)): 
    """
    Public endpoint – returns all dishes with their addons.
    Useful for the main menu page.
    """
    dishes = db.query(models.Dish).all() 
    return dishes

@router.get("/{dish_id}", response_model=DishWithAddons)
def get_dish(dish_id: int, db: Session = Depends(get_db)):
    """
    Public endpoint – returns one dish with its addons.
    Useful for 'dish details' page or order popup.
    """
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    return dish