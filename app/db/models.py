"""
Database models for the application.
"""
from typing import List, Optional

from pydantic import BaseModel


class Answer(BaseModel):
    """
    Represents a user's answer to a question.
    """
    question_id: int
    alternative_id: int


class UserAnswer(BaseModel):
    """
    Represents a collection of answers submitted by a user.
    """
    user_id: int
    answers: List[Answer]


class User(BaseModel):
    """
    Represents a user in the system.
    """
    id: Optional[int] = None
    name: str
    email: str
