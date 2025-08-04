"""
Pydantic models for defining the structure of data entities in the application.
"""
from typing import List

from pydantic import BaseModel


class Answer(BaseModel):
    """Represents a user's answer choice for a specific question."""
    question_id: int
    alternative_id: int


class UserAnswer(BaseModel):
    """Represents a collection of answers submitted by a user."""
    user_id: int
    answers: List[Answer]


class UserCreate(BaseModel):
    """Represents the data required to create a new user."""
    name: str
    email: str


class User(BaseModel):
    """Represents a user record in the system."""
    id: int
    name: str
    email: str
