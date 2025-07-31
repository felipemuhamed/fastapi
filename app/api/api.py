import json
import os

from app.db.models import User, UserCreate


def read_user():
    with open('data/users.json') as stream:
        users = json.load(stream)

    return users


def create_user(user_data: UserCreate) -> User:
    users_file_path = 'data/users.json'
    users = []

    os.makedirs(os.path.dirname(users_file_path), exist_ok=True)

    if os.path.exists(users_file_path) and os.path.getsize(users_file_path) > 0:
        with open(users_file_path, 'r') as stream:
            try:
                users = json.load(stream)
            except json.JSONDecodeError:
                users = []
    
    next_id = 1
    if users:
        # Ensure we find the max 'id' among all users for generating a new unique ID
        max_id = max(user.get('id', 0) for user in users)
        next_id = max_id + 1

    new_user_dict = {"id": next_id, "name": user_data.name}
            
    users.append(new_user_dict)

    with open(users_file_path, 'w') as stream:
        json.dump(users, stream, indent=4)

    return User(**new_user_dict)


def read_questions(position: int):
    with open('data/questions.json') as stream:
        questions = json.load(stream)

    for question in questions:
        if question['position'] == position:
            return question


def read_alternatives(question_id: int):
    alternatives_question = []
    with open('data/alternatives.json') as stream:
        alternatives = json.load(stream)

    for alternative in alternatives:
        if alternative['question_id'] == question_id:
            alternatives_question.append(alternative)

    return alternatives_question


def create_answer(payload):
    answers = []
    result = []

    with open('data/alternatives.json') as stream:
        alternatives = json.load(stream)

    for question in payload['answers']:
        for alternative in alternatives:
            if alternative['question_id'] == question['question_id']:
                answers.append(alternative['alternative'])
                break

    with open('data/cars.json') as stream:
        cars = json.load(stream)

    for car in cars:
        if answers[0] in car.values() and answers[1] in car.values() and answers[2] in car.values():
            result.append(car)

    return result


def read_result(user_id: int):
    user_result = []

    with open('data/results.json') as stream:
        results = json.load(stream)

    with open('data/users.json') as stream:
        users = json.load(stream)

    with open('data/cars.json') as stream:
        cars = json.load(stream)

    for result in results:
        if result['user_id'] == user_id:
            for user in users:
                if user['id'] == result['user_id']:
                    user_result.append({'user': user})
                    break

        for car_id in result['cars']:
            for car in cars:
                if car_id == car['id']:
                    user_result.append(car)

    return user_result
