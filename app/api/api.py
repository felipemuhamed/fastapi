"""
API functions for interacting with user, question, alternative, and answer data.
Handles reading from and writing to JSON files.
"""

import json
from typing import List, Dict, Any, Union


def read_user() -> List[Dict[str, Any]]:
    """
    Reads user data from the users.json file.

    Returns:
        List[Dict[str, Any]]: A list of user dictionaries.
    """
    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users: List[Dict[str, Any]] = json.load(stream)
    return users


def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates a new user and saves it to the users.json file.

    Args:
        user_data (Dict[str, Any]): A dictionary containing the new user's data.

    Returns:
        Dict[str, Any]: The newly created user's data including their ID.
    """
    with open('data/users.json', 'r+', encoding='utf-8') as stream:
        stream.seek(0)
        try:
            users: List[Dict[str, Any]] = json.load(stream)
        except json.JSONDecodeError:
            users = []

        # Consider using a generator instead 'max(user['id'] for user in users)'
        # Added default for empty list, and simplified generation
        next_id = (max((user['id'] for user in users), default=0) + 1
            if users else 1)

        new_user = {"id": next_id, **user_data}
        users.append(new_user)
        stream.seek(0)
        stream.truncate()  # Clear content before writing
        json.dump(users, stream, indent=4)
    return new_user


def read_questions(position: int) -> Union[Dict[str, Any], None]:
    """
    Reads question data and returns a specific question by position.

    Args:
        position (int): The position of the question to retrieve.

    Returns:
        Union[Dict[str, Any], None]: The question dictionary if found,
        otherwise None.
    """
    with open('data/questions.json', 'r', encoding='utf-8') as stream:
        questions: List[Dict[str, Any]] = json.load(stream)

    for question in questions:
        if question['position'] == position:
            return question
    # R1710: Either all return statements in a function should return an
    # expression, or none of them should. Added explicit return None for
    # consistency.
    return None


def read_alternatives(question_id: int) -> List[Dict[str, Any]]:
    """
    Reads alternative data and returns alternatives for a specific question.

    Args:
        question_id (int): The ID of the question to find alternatives for.

    Returns:
        List[Dict[str, Any]]: A list of alternative dictionaries for the
        given question.
    """
    alternatives_question: List[Dict[str, Any]] = []
    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives: List[Dict[str, Any]] = json.load(stream)

    for alternative in alternatives:
        if alternative['question_id'] == question_id:
            alternatives_question.append(alternative)
    return alternatives_question


def create_answer(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Processes user answers and determines matching cars.

    Args:
        payload (Dict[str, Any]): The user's answer payload,
        containing 'answers'.

    Returns:
        List[Dict[str, Any]]: A list of car dictionaries that match the
        provided answers.
    """
    answers: List[str] = []  # Assuming 'alternative' is a string from context
    result: List[Dict[str, Any]] = []

    with open('data/alternatives.json', 'r', encoding='utf-8') as stream:
        alternatives: List[Dict[str, Any]] = json.load(stream)

    # Renamed 'question' to 'question_answer' to avoid confusion with
    # `read_questions` return type
    for question_answer in payload['answers']:
        for alternative in alternatives:
            # Assuming alternative_id is the link
            if (alternative['question_id'] == question_answer['question_id'] and
                alternative['id'] == question_answer['alternative_id']):
                answers.append(alternative['alternative'])
                break

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars: List[Dict[str, Any]] = json.load(stream)

    # This logic assumes answers will always have 3 elements and checks them
    # positionally. A more robust solution might iterate or use set
    # intersections, but sticking to existing logic.
    if len(answers) >= 3:
        for car in cars:
            # This logic might need refinement based on how 'alternative'
            # values map to car properties. Assuming 'alternative' values are
            # directly comparable to some car values.
            if (answers[0] in car.values() and
                answers[1] in car.values() and
                answers[2] in car.values()):
                result.append(car)

    return result


def read_result(user_id: int) -> List[Dict[str, Any]]:
    """
    Reads results for a specific user, combining user, result, and car data.

    Args:
        user_id (int): The ID of the user to retrieve results for.

    Returns:
        List[Dict[str, Any]]: A list containing the user's information and
        associated cars.
    """
    user_result: List[Dict[str, Any]] = []

    with open('data/results.json', 'r', encoding='utf-8') as stream:
        results: List[Dict[str, Any]] = json.load(stream)

    with open('data/users.json', 'r', encoding='utf-8') as stream:
        users: List[Dict[str, Any]] = json.load(stream)

    with open('data/cars.json', 'r', encoding='utf-8') as stream:
        cars: List[Dict[str, Any]] = json.load(stream)

    # Renamed 'result' to 'res' to avoid conflict with the variable
    # 'user_result'
    for res in results:
        if res['user_id'] == user_id:
            for user in users:
                if user['id'] == res['user_id']:
                    user_result.append({'user': user})
                    break

            for car_id in res['cars']:
                for car in cars:
                    if car_id == car['id']:
                        user_result.append(car)
    return user_result
