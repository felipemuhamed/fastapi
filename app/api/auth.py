import json
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.db.models import UserInDB, TokenData, User

# Configuration
SECRET_KEY = "your-secret-key"  # TODO: Move to environment variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7 # Not implemented, but in architecture doc

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_user_from_db(username: str):
    """
    Simulates fetching a user from a database (users.json).
    In a real application, this would query a proper database.
    
    CRITICAL SECURITY NOTE: The current implementation implies that 'users.json'
    stores plain text passwords, which are then hashed on the fly.
    For production, passwords should ALWAYS be stored as bcrypt hashes in users.json
    (or preferably, a proper database) and loaded already hashed.
    """
    with open('data/users.json') as stream:
        users = json.load(stream)
        for user_data in users:
            # Assuming 'id' is username for simplicity here, or add a 'username' field to users.json
            if user_data.get('username') == username: # Check for 'username' field
                # If 'username' not present, fallback to 'id' or other identifier
                return UserInDB(**user_data)
            elif user_data.get('id') == username: # Fallback if 'username' not in users.json
                # This is a temporary adaptation. Ideally, users.json should have 'username' and 'hashed_password'
                # For demonstration, let's assume 'id' acts as username and 'password' is the plain text password
                # In a real scenario, you'd hash the 'password' when loading users.json
                return UserInDB(
                    username=user_data['id'],
                    email=user_data.get('email'),
                    full_name=user_data.get('full_name'),
                    disabled=user_data.get('disabled', False),
                    hashed_password=pwd_context.hash(user_data['password']) # Hash on the fly for demo
                )
    return None

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def authenticate_user(username: str, password: str) -> Optional[UserInDB]:
    user = get_user_from_db(username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user_from_db(token_data.username)
    if user is None:
        raise credentials_exception
    return User(**user.dict()) # Return as base User model without hashed_password

async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.disabled:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user
