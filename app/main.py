
"""
Main application entry point with FastAPI routes.
"""
from typing import List, Dict, Any # Reordered
from fastapi import FastAPI, HTTPException
# Removed: from starlette.responses import Response

from app.db.models import UserAnswer, UserCreate, User
from app.api import api

app = FastAPI()


@app.get("/")
def root() -> Dict[str, str]:
    """
    Root endpoint for the API.
    """
    return {"message": "Fast API in Python"}


@app.get("/user", response_model=List[User]) # Assuming read_user returns a list of users
def read_user() -> List[Dict[str, Any]]: # api.read_user returns List[Dict]
    """
    Retrieves a list of all users.
    """
    return api.read_user()


@app.get("/question/{position}", status_code=200)
def read_questions(position: int) -> Dict[str, Any]: # Removed 'response: Response' as it's unused
    """
    Retrieves a specific question by its position.
    Raises HTTPException if the question is not found.
    """
    question = api.read_questions(position)

    if not question:
        raise HTTPException(status_code=400, detail="Error: Question not found")

    return question


@app.get("/alternatives/{question_id}", response_model=List[Dict[str, Any]])
def read_alternatives(question_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves alternatives for a given question ID.
    """
    return api.read_alternatives(question_id)


@app.post("/answer", status_code=201, response_model=List[Dict[str, Any]])
# Assuming create_answer returns a list of car dicts # Split line
def create_answer(payload: UserAnswer) -> List[Dict[str, Any]]:
    """
    Receives user answers, processes them, and returns matching cars.
    """
    payload_dict = payload.dict() # Convert Pydantic model to dictionary
    return api.create_answer(payload_dict)


@app.get("/result/{user_id}", response_model=List[Dict[str, Any]])
# Assuming read_result returns a list of results (user dict + car dicts) # Split line
def read_result(user_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves the result data for a specific user.
    """
    return api.read_result(user_id)


@app.post("/user", response_model=User, status_code=201)
def create_user(user: UserCreate) -> Dict[str, Any]:
    """
    Endpoint to create a new user.
    """
    new_user = api.create_user(user.dict())
    return new_user
