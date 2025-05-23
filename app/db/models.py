from pydantic import BaseModel
from typing import List, Optional

class User(BaseModel):
    user_id: str
    name: str

# New models for JWT authentication
class LoginRequest(BaseModel):
    username: str # user_id will serve as username
    password: str

class UserInDB(User):
    hashed_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None # Corresponds to user_id

class Question(BaseModel):
    question_id: str
    text: str

class Alternative(BaseModel):
    alternative_id: str
    question_id: str
    text: str
    points: int

class UserAnswer(BaseModel):
    question_id: str
    alternative_id: str

class Answer(BaseModel):
    user_id: str
    answers: List[UserAnswer]

class Car(BaseModel):
    car_id: str
    name: str
    min_points: int
    max_points: int

class Result(BaseModel):
    user_id: str
    total_points: int
    recommended_car_id: str
    recommended_car_name: str
    user_name: Optional[str] = None
