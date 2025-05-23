from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.responses import Response
from typing import List, Optional
from datetime import timedelta

# Import models and API functions
from app.db.models import Question, Alternative, Answer, Car, Result, LoginRequest, Token, User # Added User for clarity in returns
from app.api.api import (
    read_questions,
    read_alternatives,
    create_answer,
    read_results,
    read_user as api_read_user, # Renamed to avoid clash if 'current_user' is also used
    read_cars
)

# Import authentication functions
from app.auth.auth import authenticate_user, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from app.db.models import UserInDB # Import UserInDB for type hinting in protected routes

app = FastAPI(
    title="Car Recommender API",
    description="API for recommending cars based on user answers to questions.",
    version="1.0.0",
)

@app.get("/")
async def root():
    return {"message": "Welcome to the Car Recommender API!"}

# New endpoint for token generation (login)
@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: LoginRequest):
    user = await authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.user_id}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/{user_id}", response_model=Optional[User], dependencies=[Depends(get_current_user)]) # Protected route
async def get_user_by_id(user_id: str):
    """
    Retrieve details for a specific user by their ID.
    This route now requires authentication.
    """
    user = api_read_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # `api_read_user` returns a `User` object, which does not contain hashed_password,
    # so it's safe to return directly as per `response_model=Optional[User]`.
    return user

@app.get("/questions", response_model=List[Question])
async def get_questions():
    """
    Retrieve a list of all available questions.
    """
    questions = read_questions()
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found.")
    return questions

@app.get("/alternatives", response_model=List[Alternative])
async def get_alternatives():
    """
    Retrieve a list of all available alternatives for questions.
    """
    alternatives = read_alternatives()
    if not alternatives:
        raise HTTPException(status_code=404, detail="No alternatives found.")
    return alternatives

@app.get("/cars", response_model=List[Car])
async def get_cars():
    """
    Retrieve a list of all available cars.
    """
    cars = read_cars()
    if not cars:
        raise HTTPException(status_code=404, detail="No cars found.")
    return cars

@app.post("/answers", response_model=Optional[Car])
async def submit_answer(answer: Answer, current_user: UserInDB = Depends(get_current_user)): # Protected route
    """
    Submit user answers to questions and get a recommended car.
    This route now requires authentication. The user submitting the answer
    must match the authenticated user.
    """
    if answer.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot submit answers for another user."
        )
    recommended_car = create_answer(answer)
    if not recommended_car:
        raise HTTPException(status_code=404, detail="No car recommended based on your answers.")
    return recommended_car

@app.get("/results", response_model=List[Result], dependencies=[Depends(get_current_user)]) # Protected route
async def get_results():
    """
    Retrieve a list of all calculated results.
    This route now requires authentication.
    """
    results = read_results()
    if not results:
        raise HTTPException(status_code=404, detail="No results found.")
    return results

@app.get("/results/{user_id}", response_model=List[Result], dependencies=[Depends(get_current_user)]) # Protected route
async def get_results_by_user(user_id: str, current_user: UserInDB = Depends(get_current_user)):
      """
    Retrieve results for a specific user.
    This route now requires authentication and checks if the authenticated user
    is requesting their own results.
    """
    if user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access results for another user."
        )
    all_results = read_results()
    user_results = [res for res in all_results if res.user_id == user_id]
    if not user_results:
        raise HTTPException(status_code=404, detail="No results found for this user.")
    return user_results
