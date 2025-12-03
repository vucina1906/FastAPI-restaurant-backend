from fastapi import APIRouter,Depends 
from sqlalchemy.orm import Session 
from app.routers.auth import get_current_user 
from app.database import get_db 
from app import models 

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me") 
def get_me(current_user:models.User=Depends(get_current_user)): 
    return {"id":current_user.id,"email":current_user.email,"is_admin":current_user.is_admin}