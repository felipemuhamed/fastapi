from pydantic import BaseModel
from typing import List, Optional

class Answer(BaseModel):
    question_id: int
    alternative_id: int

class UserAnswer(BaseModel):
    user_id: int
    answers: List[Answer]

# New models for JWT authentication
class User(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None

class UserInDB(User):
    hashed_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None