import json
from typing import List, Dict, Any, Optional
from pathlib import Path

# Assume models are imported from app.db.models
from app.db.models import User, Question, Alternative, Car, Result, UserAnswer, Answer, UserInDB # Added UserInDB

DATA_PATH = Path("data/")

def _read_json_file(filename: str) -> List[Dict[str, Any]]:
    """Helper to read a JSON file."""
    file_path = DATA_PATH / filename
    if not file_path.exists():
        return []
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def read_users() -> List[User]:
    """Reads users from users.json, returning basic User objects."""
    users_data = _read_json_file("users.json")
    return [User(user_id=user['user_id'], name=user['name']) for user in users_data] # Explicitly use User fields to exclude hashed_password

def read_users_for_auth() -> List[UserInDB]:
    """Reads users from users.json including hashed passwords, returning UserInDB objects."""
    users_data = _read_json_file("users.json")
    # Filter out users without hashed_password to avoid Pydantic validation errors
    users_with_passwords = [
        UserInDB(**user) for user in users_data if 'hashed_password' in user
    ]
    return users_with_passwords

def read_user(user_id: str) -> Optional[User]:
    """Reads a single user by ID."""
    users = read_users()
    return next((user for user in users if user.user_id == user_id), None)

def read_questions() -> List[Question]:
    """Reads questions from questions.json."""
    questions_data = _read_json_file("questions.json")
    return [Question(**q) for q in questions_data]

def read_alternatives() -> List[Alternative]:
    """Reads alternatives from alternatives.json."""
    alternatives_data = _read_json_file("alternatives.json")
    return [Alternative(**a) for a in alternatives_data]

def read_cars() -> List[Car]:
    """Reads cars from cars.json."""
    cars_data = _read_json_file("cars.json")
    return [Car(**c) for c in cars_data]

def read_results() -> List[Result]:
    """Reads results from results.json."""
    results_data = _read_json_file("results.json")
    # Enhance results with user name from users.json
    users_map = {user.user_id: user.name for user in read_users()} # This still uses basic read_users
    enhanced_results = []
    for res_data in results_data:
        result = Result(**res_data)
        result.user_name = users_map.get(result.user_id)
        enhanced_results.append(result)
    return enhanced_results

def create_answer(answer: Answer) -> Optional[Car]:
    """
    Processes user answers to determine a recommended car based on total points.
    """
    all_alternatives = read_alternatives()
    all_cars = read_cars()

    user_total_points = 0
    for user_answer in answer.answers:
        # Find the alternative for the given question and alternative ID
        matched_alternative = next(
            (alt for alt in all_alternatives
             if alt.question_id == user_answer.question_id and alt.alternative_id == user_answer.alternative_id),
            None
        )
        if matched_alternative:
            user_total_points += matched_alternative.points
        else:
            # Handle cases where an invalid alternative or question ID is provided
            # For this example, we'll just skip, but in a real app, you might raise an error
            print(f"Warning: Could not find alternative {user_answer.alternative_id} for question {user_answer.question_id}")

    # Determine the recommended car
    recommended_car = None
    for car in all_cars:
        if car.min_points <= user_total_points <= car.max_points:
            recommended_car = car
            break # Assume only one car matches or the first match is sufficient

    return recommended_car
