from fastapi import APIRouter,Depends,HTTPException,status #APIRouter → lets us group routes (like auth routes, dishes routes, etc.);Depends → FastAPI’s dependency injection system (we’ll use it for DB session);HTTPException → to raise errors with status codes and messages;status → provides named HTTP status codes (like status.HTTP_201_CREATED);Session → type hint for SQLAlchemy session, used in our dependency.
from sqlalchemy.orm import Session 
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app import models,schemas, database #models → for models.User
from app.database import get_db #our DB session dependency
from app.schemas import UserCreate,UserOut,UserLogin,Token #schema used for request body (email + password)schema used for response (id + email only)
from app.utils import get_password_hash,verify_password,create_access_token #unction from utils.py to hash the password
from app.config import ACCESS_TOKEN_EXPIRE_MINUTES,SECRET_KEY,ALGORITHM 
from datetime import timedelta 
from jose import JWTError,jwt 

router = APIRouter( #All routes here will start with /auth ;e.g. /auth/register;tags=["Auth"] → groups endpoints in Swagger UI under Auth
    prefix="/auth",
    tags=["Auth"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login") #Swagger now knows where to send login requests;Any endpoint that includes Depends(oauth2_scheme) becomes protected

@router.post("/register",response_model=UserOut,status_code=status.HTTP_201_CREATED) #@router.post("/register") → HTTP POST on /auth/register;response_model=UserOut → what we return will be filtered/validated by this schema 
def register_user(user:UserCreate,db:Session=Depends(get_db)): #user: UserCreate → FastAPI parses JSON body into this schema;db: Session = Depends(get_db) → FastAPI calls get_db() and injects DB session
    #Check if email already exist 
    existing_user = db.query(models.User).filter(models.User.email==user.email).first() #db.query(models.User) → SELECT * FROM users; .filter(models.User.email == user.email) → WHERE email = provided email; .first() → returns first match or None
    if existing_user: 
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        ) 
    #Hash the password 
    hashed_password = get_password_hash(user.password) 
    #Create new user instance #Instantiates SQLAlchemy User model;Doesn’t hit the DB yet, just an in-memory object
    new_user = models.User( 
        email=user.email,
        password=hashed_password,
    )
    #Save user to db 
    db.add(new_user) #stage the object for insertion
    db.commit() #execute INSERT into the DB
    db.refresh(new_user) #eload from DB (now it has an ID, etc.)
    
    return new_user #We return the SQLAlchemy object;FastAPI + Pydantic (UserOut with orm_mode=True) will convert it to: {"id": 1,"email": "your@email.com"}

@router.post("/login", response_model=Token)
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Find user by email
    db_user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(form_data.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(
        data={"sub": str(db_user.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"access_token": access_token, "token_type": "bearer"}


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user

#Use down bellow function just once to create an admin  
#@router.post("/make-admin/{user_id}")
#def make_admin(user_id: int, db: Session = Depends(get_db)):
    #user = db.query(models.User).filter(models.User.id == user_id).first()
    #if not user:
        #raise HTTPException(status_code=404, detail="User not found")

    #user.is_admin = True
    #db.commit()
    #return {"message": f"User {user.email} is now admin"}


def admin_required(current_user:models.User=Depends(get_current_user)): 
    if not current_user.is_admin: 
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user 




