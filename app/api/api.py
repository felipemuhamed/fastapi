"""
API functions for interacting with data files.
"""
import json
from typing import Dict, Any, List, Optional

from app.db.models import UserAnswer # Import UserAnswer from models


def read_user() -> List[Dict[str, Any]]:
    """
    Reads user data from the users.json file.
    """
    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = json.load(stream)
    return users


def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates a new user and saves it to the users.json file.
    Checks for duplicate emails.
    """
    users_file_path = 'data/users.json'
    users = []
    try:
        with open(users_file_path, 'r', encoding='utf-8') as stream:
            users = json.load(stream)
    except FileNotFoundError:
        # If the file doesn't exist, start with an empty list
        users = []

    # Check if email already exists
    for user in users:
        if user['email'] == user_data['email']:
            return {'detail': 'Email already registered'}

    # Generate new ID
    if users:
        next_id = max(user['id'] for user in users) + 1
    else:
        next_id = 1

    user_data['id'] = next_id
    users.append(user_data)

    with open(users_file_path, 'w', encoding='utf-8') as stream:
        json.dump(users, stream, indent=4)

    return user_data


def read_questions(position: int) -> Optional[Dict[str, Any]]:
    """
    Reads a question based on its position from the questions.json file.
    """
    with open('data/questions.json', 'r', encoding='utf-8') as stream:
        questions = json.load(stream)

    for question in questions:
        if question['position'] == position:
            return question
    return None # Explicitly return None if no question is found


def read_alternatives(question_id: int) -> List[Dict[str, Any]]:
    """
    Reads alternatives for a given question ID from the alternatives.json file.
    """
    alternatives_question = []
    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = json.load(stream)

    for alternative in alternatives:
        if alternative['question_id'] == question_id:
            alternatives_question.append(alternative)

    return alternatives_question


def create_answer(payload: UserAnswer) -> List[Dict[str, Any]]:
    """
    Processes user answers and returns matching cars from cars.json.
    """
    answers_from_alternatives = []
    result_cars = []
    payload_dict = payload.dict() # Convert Pydantic model to dict for processing

    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = json.load(stream)

    for user_answer in payload_dict['answers']:
        for alternative in alternatives:
            if (alternative['question_id'] == user_answer['question_id'] and
                    alternative['id'] == user_answer['alternative_id']):
                answers_from_alternatives.append(alternative['alternative'])
                break

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = json.load(stream)

    for car in cars:
        if all(ans in car.values() for ans in answers_from_alternatives):
            result_cars.append(car)

    return result_cars


def read_result(user_id: int) -> List[Dict[str, Any]]:
    """
    Reads user results and associated car information.
    """
    user_result_data = []

    with open('data/results.json', 'r', encoding='utf-8') as stream:
        results = json.load(stream)

    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = json.load(stream)

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = json.load(stream)

    found_result = next((res for res in results if res['user_id'] == user_id), None)

    if found_result:
        found_user = next((u for u in users if u['id'] == found_result['user_id']), None)
        if found_user:
            user_result_data.append({'user': found_user})

        for car_id in found_result['cars']:
            found_car = next((c for c in cars if c['id'] == car_id), None)
            if found_car:
                user_result_data.append(found_car)

    return user_result_data
