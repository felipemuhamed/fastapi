
"""
Pydantic models for database entities.
"""
from typing import List
from pydantic import BaseModel


class Answer(BaseModel):
    """
    Represents a user's answer to a question.
    """
    question_id: int
    alternative_id: int


class UserAnswer(BaseModel):
    """
    Represents a user's collection of answers.
    """
    user_id: int
    answers: List[Answer]


class UserCreate(BaseModel):
    """
    Model for creating a new user.
    """
    name: str
    email: str


class User(BaseModel):
    """
    Model for an existing user.
    """
    id: int
    name: str
    email: str
