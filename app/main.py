"""
Main FastAPI application for user management, questions, answers, and results.
"""

from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException

from app.db.models import UserAnswer, UserCreate
from app.api import api

app = FastAPI()


@app.get("/")
def root() -> Dict[str, str]:
    """
    Root endpoint that returns a welcome message.
    """
    return {"message": "Fast API in Python"}


@app.get("/user")
def read_all_users() -> List[Dict[str, Any]]:
    """
    Retrieves all registered users.
    """
    return api.read_user()


@app.post("/user", status_code=201)
def create_new_user(user: UserCreate) -> Dict[str, Any]:
    """
    Creates a new user.

    Args:
        user (UserCreate): User data for creation.

    Returns:
        Dict[str, Any]: The newly created user's data.
    """
    new_user = api.create_user(user.dict())
    return new_user


@app.get("/question/{position}", status_code=200)
def get_question_by_position(position: int) -> Dict[str, Any]:
    """
    Retrieves a question by its position.

    Args:
        position (int): The position of the question.

    Returns:
        Dict[str, Any]: The question data.

    Raises:
        HTTPException: If the question is not found.
    """
    question = api.read_questions(position)

    if not question:
        raise HTTPException(status_code=400, detail="Question not found")

    return question


@app.get("/alternatives/{question_id}")
def get_alternatives_for_question(question_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves alternatives for a specific question.

    Args:
        question_id (int): The ID of the question.

    Returns:
        List[Dict[str, Any]]: A list of alternatives.
    """
    return api.read_alternatives(question_id)


@app.post("/answer", status_code=201)
def submit_answer(payload: UserAnswer) -> List[Dict[str, Any]]:
    """
    Submits user answers and returns matching cars.

    Args:
        payload (UserAnswer): The user's answer payload.

    Returns:
        List[Dict[str, Any]]: A list of cars that match the answers.
    """
    # Incompatible types in assignment (expression has type \"dict[str, Any]\",
    # variable has type \"UserAnswer\"). The `payload` variable itself is
    # `UserAnswer`. It's fine to pass `payload.dict()` to `api.create_answer`
    # and not reassign `payload` to the dictionary result.
    return api.create_answer(payload.dict())


@app.get("/result/{user_id}")
def get_user_result(user_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves the results for a specific user.

    Args:
        user_id (int): The ID of the user.

    Returns:
        List[Dict[str, Any]]: The user's result data including user info
        and matched cars.
    """
    return api.read_result(user_id)
