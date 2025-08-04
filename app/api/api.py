api functions for interacting with data files.
import json
import os
from typing import List, Dict, Any, Optional


def read_user() -> List[Dict[str, Any]]:
    """Reads user data from users.json."""
    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = json.load(stream)

    return users


def read_questions(position: int) -> Optional[Dict[str, Any]]:
    """Reads questions data from questions.json and returns the question at a specific position."""
    with open('data/questions.json', 'r', encoding='utf-8') as stream:
        questions = json.load(stream)

    for question in questions:
        if question['position'] == position:
            return question
    return None


def read_alternatives(question_id: int) -> List[Dict[str, Any]]:
    """Reads alternatives data from alternatives.json and filters by question_id."""
    alternatives_question: List[Dict[str, Any]] = []
    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = json.load(stream)

    for alternative in alternatives:
        if alternative['question_id'] == question_id:
            alternatives_question.append(alternative)

    return alternatives_question


def create_answer(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Processes user answers and returns matching cars."""
    answers: List[str] = []
    result: List[Dict[str, Any]] = []

    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = json.load(stream)

    for question in payload['answers']:
        for alternative in alternatives:
            if alternative['question_id'] == question['question_id']:
                answers.append(alternative['alternative'])
                break

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = json.load(stream)

    for car in cars:
        if answers[0] in car.values() and answers[1] in car.values() and answers[2] in car.values():
            result.append(car)

    return result


def read_result(user_id: int) -> List[Dict[str, Any]]:
    """Reads user results and associated car data."""
    user_result: List[Dict[str, Any]] = []

    with open('data/results.json', 'r', encoding='utf-8') as stream:
        results = json.load(stream)

    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = json.load(stream)

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = json.load(stream)

    for result_item in results:
        if result_item['user_id'] == user_id:
            for user in users:
                if user['id'] == result_item['user_id']:
                    user_result.append({'user': user})
                    break

        # Ensure 'cars' key exists and is a list before iterating
        if 'cars' in result_item and isinstance(result_item['cars'], list):
            for car_id in result_item['cars']:
                for car in cars:
                    if car_id == car['id']:
                        user_result.append(car)
                        break # Stop once car is found

    return user_result


def create_user() -> int:
    """Creates a new user and returns their ID."""
    users: List[Dict[str, Any]] = []
    file_path = 'data/users.json'

    # Ensure the directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        with open(file_path, 'r', encoding='utf-8') as stream:
            try:
                users = json.load(stream)
            except json.JSONDecodeError:
                # Handle empty or malformed JSON file
                users = []
    
    if not isinstance(users, list): # Ensure users is a list
        users = []

    new_id = 1
    if users:
        # Assuming users are dicts with an 'id' key
        existing_ids = [user.get('id') for user in users if isinstance(user, dict) and 'id' in user]
        # Filter out None values from existing_ids before finding max
        valid_existing_ids = [id_val for id_val in existing_ids if id_val is not None]
        if valid_existing_ids:
            new_id = max(valid_existing_ids) + 1
        
    new_user = {"id": new_id}
    users.append(new_user)

    with open(file_path, 'w', encoding='utf-8') as stream:
        json.dump(users, stream, indent=4)

    return new_id
