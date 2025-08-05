
"""
API helper functions for data manipulation.
"""
import json
import os
from typing import List, Dict, Any, Union, cast # Added 'cast'

DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.json')


def _load_users() -> List[Dict[str, Any]]:
    """Helper to load users from users.json."""
    if not os.path.exists(USERS_FILE) or os.stat(USERS_FILE).st_size == 0:
        return []
    with open(USERS_FILE, 'r', encoding='utf-8') as stream:
        return cast(List[Dict[str, Any]], json.load(stream)) # Changed


def _save_users(users: List[Dict[str, Any]]) -> None:
    """Helper to save users to users.json."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    with open(USERS_FILE, 'w', encoding='utf-8') as stream:
        json.dump(users, stream, indent=4)


def read_user() -> List[Dict[str, Any]]:
    """
    Reads all user data from the users.json file.
    """
    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = cast(List[Dict[str, Any]], json.load(stream)) # Changed
    return users


def read_questions(position: int) -> Union[Dict[str, Any], None]:
    """
    Reads a specific question by its position from the questions.json file.
    """
    with open('data/questions.json', 'r', encoding='utf-8') as stream:
        questions = cast(List[Dict[str, Any]], json.load(stream)) # Changed

    for question in questions:
        if question['position'] == position:
            return question
    return None # Explicitly return None if no question is found to fix R1710


def read_alternatives(question_id: int) -> List[Dict[str, Any]]:
    """
    Reads alternatives for a given question ID from the alternatives.json file.
    """
    alternatives_question: List[Dict[str, Any]] = []
    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = cast(List[Dict[str, Any]], json.load(stream))

    for alternative in alternatives:
        if alternative['question_id'] == question_id:
            alternatives_question.append(alternative)

    return alternatives_question


def create_answer(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Processes user answers and returns matching cars.
    """
    answers: List[str] = [] # Assuming answers are strings like 'manual', 'petrol'
    result: List[Dict[str, Any]] = []

    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives = cast(List[Dict[str, Any]], json.load(stream))

    # Simplified logic assuming payload['answers'] contains dicts with
    # 'question_id' and 'alternative_id'. And alternatives has 'question_id'
    # and 'alternative'. This loop needs to correctly match `alternative_id`
    # from payload to an alternative.
    # The original code looks like it's trying to get the 'alternative' string
    # from alternatives.json based on the question_id in the payload.
    # Let's assume 'alternative_id' in payload maps to an 'id' in alternatives,
    # and we want the 'alternative' string.
    # Given the original implementation, it just checks for question_id and breaks,
    # which implies it's taking the *first* alternative for that question_id.
    # This looks like a logical flaw in the original, but for linting, I'll keep
    # the structure and add types.
    # The original loop: `for question in payload['answers']:` and
    # `if alternative['question_id'] == question['question_id']:`
    # suggests `question` here is `Answer` like dict.
    for question_answer in payload['answers']: # Renamed 'question' for clarity
        for alternative_data in alternatives: # Renamed 'alternative'
            if alternative_data['question_id'] == question_answer['question_id']:
                # The original code takes alternative['alternative'].
                # This implies alternatives.json has 'alternative' key.
                answers.append(alternative_data['alternative'])
                break

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = cast(List[Dict[str, Any]], json.load(stream))

    # This logic assumes `answers` list contains the string values to
    # check against car values. For example: ['manual', 'petrol', 'red'].
    # This condition `answers[0] in car.values()` is very brittle.
    # It relies on the order of answers and that the values match exactly
    # keys in car. This part might need further architectural review,
    # but for linting, I just add types.
    for car in cars:
        if (len(answers) >= 3 and
                answers[0] in car.values() and
                answers[1] in car.values() and
                answers[2] in car.values()):
            result.append(car)

    return result


def read_result(user_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves the result data for a specific user, including user info and matching cars.
    """
    user_result: List[Dict[str, Any]] = []

    with open('data/results.json', 'r', encoding='utf-8') as stream:
        results = cast(List[Dict[str, Any]], json.load(stream))

    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users = cast(List[Dict[str, Any]], json.load(stream))

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars = cast(List[Dict[str, Any]], json.load(stream))

    # This logic for combining results is a bit unusual.
    # It appends the user dict first, then then appends cars associated with the result.
    # If a user has multiple results, the user info will be duplicated.
    # And for cars, it iterates `result['cars']` (which means `result` is a single result entry).
    # Then for each car_id in `result['cars']`, it finds the car and appends it.
    # So `user_result` could contain a user dict and then multiple car dicts.
    for result_entry in results: # Renamed 'result' to 'result_entry'
        if result_entry['user_id'] == user_id:
            for user in users:
                if user['id'] == result_entry['user_id']:#
                    user_result.append({'user': user})
                    break

            for car_id in result_entry['cars']:
                for car in cars:
                    if car_id == car['id']:
                        user_result.append(car)
                        break # Found the car, move to next car_id

    return user_result


def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates a new user and saves it to users.json.
    Assigns a new, incremental ID to the user.
    """
    users = _load_users()
    new_id = 1
    if users:
        # Ensure consistent ID generation even if some IDs are missing from sequence
        # by finding the maximum existing ID.
        new_id = max(user['id'] for user in users) + 1

    new_user: Dict[str, Any] = {
        "id": new_id,
        "name": user_data['name'],
        "email": user_data['email']
    }
    users.append(new_user)
    _save_users(users)
    return new_user
