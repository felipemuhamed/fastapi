"""
Main FastAPI application entry point.
"""
from typing import Dict, Any, List

from fastapi import FastAPI, HTTPException

from app.db.models import UserAnswer, User
from app.api import api

app = FastAPI()


@app.get("/")
def root() -> Dict[str, str]:
    """
    Root endpoint that returns a welcome message.
    """
    return {"message": "Fast API in Python"}


@app.get("/user")
def read_user() -> List[Dict[str, Any]]:
    """
    Retrieves a list of all users.
    """
    return api.read_user()


@app.post("/user", status_code=201)
def create_user(user: User) -> Dict[str, Any]:
    """
    Creates a new user.
    Raises HTTPException if the email is already registered.
    """
    user_data = user.dict(exclude_unset=True)
    created_user = api.create_user(user_data)

    if 'detail' in created_user and created_user['detail'] == 'Email already registered':
        raise HTTPException(status_code=400, detail="Email already registered")

    return created_user


@app.get("/question/{position}", status_code=200)
def read_questions(position: int) -> Dict[str, Any]:
    """
    Retrieves a question by its position.
    Raises HTTPException if the question is not found.
    """
    question = api.read_questions(position)

    if not question:
        raise HTTPException(status_code=404, detail="Question not found") # Changed 400 to 404 for clarity

    return question


@app.get("/alternatives/{question_id}")
def read_alternatives(question_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves alternatives for a given question ID.
    """
    return api.read_alternatives(question_id)


@app.post("/answer", status_code=201)
def create_answer(payload: UserAnswer) -> List[Dict[str, Any]]:
    """
    Processes user answers and returns matching car recommendations.
    """
    return api.create_answer(payload)


@app.get("/result/{user_id}")
def read_result(user_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves the result and associated car information for a given user ID.
    """
    return api.read_result(user_id)
