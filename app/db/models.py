from pydantic import BaseModel
from typing import List


class Answer(BaseModel):
    question_id: int
    alternative_id: int


class UserAnswer(BaseModel):
    user_id: int
    answers: List[Answer]


class User(BaseModel):
    id: int
    name: str


class UserCreate(BaseModel):
    name: str
