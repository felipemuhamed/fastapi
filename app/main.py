from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from starlette.responses import Response

from app.db.models import UserAnswer, Token # Import Token model
from app.api import api
from app.api.auth import authenticate_user, create_access_token, get_current_active_user # Import auth functions
from app.db.models import User # Import User model for dependency

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Fast API in Python"}

# New endpoint for token generation
@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": user.username}
    )
    return {"access_token": access_token, "token_type": "bearer"}

# Example of a protected route
@app.get("/users/me/", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@app.get("/user")
def read_user():
    return api.read_user()

@app.get("/user/{user_id}")
def read_user_id(user_id: int):
    return api.read_user_id(user_id)

@app.get("/questions")
def read_questions():
    return api.read_questions()

@app.get("/question/{position}")
def read_question(position: int):
    return api.read_question(position)

@app.get("/alternatives/{question_id}")
def read_alternatives(question_id: int):
    return api.read_alternatives(question_id)

@app.post("/answer", status_code=201)
def create_answer(payload: UserAnswer):
    payload = payload.dict()
    return api.create_answer(payload)

@app.get("/result/{user_id}")
def read_result(user_id: int):
    return api.read_result(user_id)
