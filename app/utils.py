from passlib.context import CryptContext #CryptContext is a Passlib helper that:;Knows which algorithms we use;Handles hashing and verification for us
#install exact version pip install "bcrypt==3.2.0"
#Configure hashing algorithm 
from datetime import datetime,timedelta
from jose import JWTError,jwt 
from typing import Optional
from app.config import SECRET_KEY,ALGORITHM

pwd_context = CryptContext(schemes=['bcrypt'],deprecated="auto") #We create a global pwd_context object:;schemes=["bcrypt"] → use bcrypt as our hashing algorithm;deprecated="auto" → handles any old schemes automatically if we ever migrate

def get_password_hash(password:str) -> str:
    print("HASHING PASSWORD:", password)
    return pwd_context.hash(password) 

def verify_password(plain_password:str,hashed_password:str) -> bool: 
    return pwd_context.verify(plain_password,hashed_password) 

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=60)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

