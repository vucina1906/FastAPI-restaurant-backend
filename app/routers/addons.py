from fastapi import APIRouter,Depends,HTTPException #APIRouter → groups routes related to addons.;Depends → injects dependencies (DB session, admin check).;HTTPException → return errors like 400, 404, 403. 
from sqlalchemy.orm import Session #SQLAlchemy session used to run database queries.

from app.database import get_db #Provides database session automatically for every request 
from app import models
 #We need models.Addon and models.Dish 
from app.schemas import AddonCreate,AddonOut #We need models.Addon and models.Dish 
from app.routers.auth import admin_required #Ensures only admin can create addons. 


#Router definition 
router = APIRouter(
    prefix="/addons",
    tags=["Addons"]
)
#Create addon (ADMIN)
@router.post("/",response_model=AddonOut) #URL: /addons/;Method: POST;Response: JSON matching AddonOut schema 
def create_addon(
    addon:AddonCreate,#API receives JSON, validated against AddonCreate schema.
    db:Session=Depends(get_db),#we get active SQLAlchemy DB session.
    admin=Depends(admin_required)#→ user must be admin;if not admin → 403 error;if admin → function continues
): 
    #Check if dish exist,before creating addon, we must ensure dish exists
    dish = db.query(models.Dish).filter(models.Dish.id==addon.dish_id).first() 
    if not dish: 
        raise HTTPException(status_code=404,detail="Dish not found") 
    
    #Check duplicate addon for same dish, this prevent admin for creating duplicate addons for same dish
    existing = db.query(models.Addon).filter(
        models.Addon.name == addon.name,
        models.Addon.dish_id == addon.dish_id
    ).first()
    
    if existing: 
        raise HTTPException(status_code=400, detail="Addon already exists for this dish")
    
    #Create addon 
    new_addon = models.Addon(
        name=addon.name,
        price=addon.price,
        dish_id=addon.dish_id
    )
    db.add(new_addon) 
    db.commit()
    db.refresh(new_addon) 
    return new_addon 

#List addons for a dish 

@router.get("/{dish_id}", response_model=list[AddonOut])#URL: /addons/3;Returns all addons for dish with ID = 3Public endpoint (no authentication)
def list_addons(dish_id: int, db: Session = Depends(get_db)):

    addons = db.query(models.Addon).filter(models.Addon.dish_id == dish_id).all()#Returns list of addons.

    if not addons:
        return []   # No addons for this dish (still valid)

    return addons  

print("DEBUG MODELS:", models)
print("MODELS FILE:", models.__file__)