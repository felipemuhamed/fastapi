main application file for the FastAPI server.
from fastapi import FastAPI, HTTPException
from starlette.responses import Response

from app.db.models import UserAnswer
from app.api import api

app = FastAPI()


@app.get("/")
def root() -> Dict[str, str]:
    """Root endpoint returning a welcome message."""
    return {"message": "Fast API in Python"}


@app.get("/user")
def read_user_endpoint() -> list: # Assuming api.read_user returns a list
    """Endpoint to read user data."""
    return api.read_user()


@app.get("/question/{position}", status_code=200)
de
f read_questions_endpoint(position: int) -> Dict[str, Any]:
    """Endpoint to read a specific question by position."""
    question = api.read_questions(position)

    if not question:
        raise HTTPException(status_code=400, detail="Error: Question not found")

    return question


@app.get("/alternatives/{question_id}")
def read_alternatives_endpoint(question_id: int) -> list:
    """Endpoint to read alternatives for a given question ID."""
    return api.read_alternatives(question_id)


@app.post("/answer", status_code=201)
def create_answer_endpoint(payload: UserAnswer) -> list:
    """Endpoint to submit user answers and get results."""
    # Ensure payload is correctly converted to a dictionary matching expected input for api.create_answer
    payload_dict = payload.model_dump() # Use model_dump() for Pydantic v2+, or .dict() for v1

    return api.create_answer(payload_dict)


@app.get("/result/{user_id}")
def read_result_endpoint(user_id: int) -> list:
    """Endpoint to get results for a specific user."""
    return api.read_result(user_id)


@app.post("/user", status_code=201)
def create_user_endpoint() -> Dict[str, int]:
    """Endpoint to create a new user."""
    new_user_id = api.create_user()
    return {"id": new_user_id}
