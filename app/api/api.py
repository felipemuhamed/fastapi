"""
API functions for interacting with application data stored in JSON files.
These functions handle reading from and writing to local data files.
"""
import json
import os
from typing import Optional, List, Dict, Any

from app.db.models import User, UserCreate, UserAnswer, Answer # Import Answer as well for type hinting within UserAnswer access


def read_user() -> List[Dict[str, Any]]:
    """Reads all user records from the users.json file."""
    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = json.load(stream)
    return users


def read_questions(position: int) -> Optional[Dict[str, Any]]:
    """Reads a specific question by its position from the questions.json file."""
    with open('data/questions.json', 'r', encoding='utf-8') as stream:
        questions = json.load(stream)
    for question in questions:
        if question['position'] == position:
            return question
    return None # Explicitly return None if no question is found


def read_alternatives(question_id: int) -> List[Dict[str, Any]]:
    """Reads alternatives for a given question ID from the alternatives.json file."""
alternatives_question = []
    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = json.load(stream)
    for alternative in alternatives:
        if alternative['question_id'] == question_id:
            alternatives_question.append(alternative)
    return alternatives_question


def create_answer(payload: UserAnswer) -> List[Dict[str, Any]]:
    """ Processes user answers from the payload and finds matching cars.
    Note: The logic for matching cars assumes 3 answers.
    """
    answers_values = []
    result_cars = []

    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = json.load(stream)

    for user_ans in payload.answers: # Iterate through Pydantic Answer objects
        for alternative in alternatives:
            if alternative['question_id'] == user_ans.question_id and \
               alternative['id'] == user_ans.alternative_id: # Assume alternative['id'] matches alternative_id
                answers_values.append(alternative['alternative'])
                break

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = json.load(stream)

    # This part of the logic implies a fixed number of answers (3 in this case).
    # If the number of answers can vary, this will need a more robust solution.
    if len(answers_values) >= 3: # Added check to prevent IndexError
        for car in cars:
            # Check if all collected answer values are present in the car's values
            if all(val in car.values() for val in answers_values):
                result_cars.append(car)

    return result_cars


def read_result(user_id: int) -> List[Dict[str, Any]]:
    """Reads the quiz results for a specific user ID, combining user info and matched cars."""
    user_result_data = []

    with open('data/results.json', 'r', encoding='utf-8') as stream:
        results = json.load(stream)

    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = json.load(stream)

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = json.load(stream)

    for result_entry in results:
        if result_entry['user_id'] == user_id:
            # Append user info
            for user in users:
                if user['id'] == result_entry['user_id']:
                    user_result_data.append({'user': user})
                    break
            # Append associated cars for this user's result
            for car_id in result_entry['cars']:
                for car in cars:
                    if car_id == car['id']:
                        user_result_data.append(car)
                        break # Found the car, move to next car_id

    return user_result_data


def create_user(user_data: UserCreate) -> User:
    """Creates a new user, assigns an ID, and saves the user record to users.json."""
    users_file_path = 'data/users.json'
    users = []

    if os.path.exists(users_file_path):
        with open(users_file_path, 'r', encoding='utf-8') as f:
            try:
                users = json.load(f)
            except json.JSONDecodeError:
                # Handle empty or malformed JSON file gracefully
                users = []

    next_id = 1
    if users:
        # Find the maximum existing ID and increment. Use default=0 for empty list case.
        next_id = max((u['id'] for u in users if 'id' in u), default=0) + 1

    new_user_dict = user_data.model_dump() # Use .model_dump() for Pydantic v2
    new_user_dict['id'] = next_id

    users.append(new_user_dict)

    with open(users_file_path, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=4)

    return User(**new_user_dict)
