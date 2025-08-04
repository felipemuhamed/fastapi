"""
Main FastAPI application entry point, defining all API endpoints.
"""
from fastapi import FastAPI, HTTPException, status # Grouped fastapi imports

from app.db.models import UserAnswer, User, UserCreate # First party imports
from app.api import api # First party imports

app = FastAPI()


@app.get("/")
def root() -> dict:
    """Root endpoint returning a simple welcome message."""
    return {"message": "Fast API in Python"}


@app.get("/user")
def read_user_endpoint() -> list:
    """Retrieves a list of all users from the database."""
    return api.read_user()


@app.get("/question/{position}", status_code=status.HTTP_200_OK)
def read_questions_endpoint(position: int) -> dict: # Removed unused 'response' argument
    """Retrieves a question by its position."""
    question = api.read_questions(position)

    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    return question


@app.get("/alternatives/{question_id}")
def read_alternatives_endpoint(question_id: int) -> list:
    """Retrieves alternatives for a specific question ID."""
    return api.read_alternatives(question_id)


@app.post("/answer", status_code=status.HTTP_201_CREATED)
def create_answer_endpoint(payload: UserAnswer) -> list:
    """Submits user answers and returns matching car results."""
    # The payload is already a Pydantic model (UserAnswer), pass it directly to the API function.
    return api.create_answer(payload)


@app.get("/result/{user_id}")
def read_result_endpoint(user_id: int) -> list:
    """Retrieves the quiz result for a specific user ID."""
    return api.read_result(user_id)


@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(user: UserCreate) -> User:
    """Creates a new user record."""
    created_user = api.create_user(user)
    return created_user
