import json
import os
from typing import List, Dict

# Assume existing functions like read_user, read_questions, read_alternatives are present above this line.
# For example:
# def read_user():
#     with open('data/users.json', 'r', encoding='utf-8') as stream:
#         return json.load(stream)
#
# def read_questions(position: int):
#     with open('data/questions.json', 'r', encoding='utf-8') as stream:
#         questions = json.load(stream)
#     for question in questions:
#         if question['position'] == position:
#             return question
#     return None # Or raise HTTPException(404) if integrated with FastAPI exceptions

# Function to save a user's answer
def create_answer(new_answer_payload: Dict) -> Dict:
    """
    Saves a user's answer payload to the answers data store.

    This function reads existing answers from 'data/answers.json',
    appends the new answer payload, and writes the entire updated
    list back to the file. It handles cases where the file might
    not exist initially or contains invalid JSON, ensuring the
    data store remains consistent.

    Args:
        new_answer_payload (Dict): A dictionary representation of the
                                   UserAnswer model, typically converted
                                   from a Pydantic model via .dict().

    Returns:
        Dict: A confirmation message and the submitted answer payload.

    Raises:
        IOError: If there's an issue writing the data to the file
                 (e.g., permission denied, disk full).
    """
    answers_file_path = 'data/answers.json'
    all_answers = []

    # Ensure the 'data' directory exists.
    # This prevents FileNotFoundError if the directory itself is missing.
    os.makedirs(os.path.dirname(answers_file_path), exist_ok=True)

    try:
        # Attempt to load existing answers.
        # Use 'r' for read mode and 'encoding' for consistency.
        with open(answers_file_path, 'r', encoding='utf-8') as stream:
            all_answers = json.load(stream)

        # Validate that the loaded content is a list. If not, re-initialize.
        # This protects against cases where the file might contain a single object
        # or other unexpected JSON structure.
        if not isinstance(all_answers, list):
            print(f"Warning: {answers_file_path} content is not a list. Re-initializing answers data.")
            all_answers = []
    except FileNotFoundError:
        # If the file doesn't exist, this is expected for the first answer submission.
        # Start with an empty list, which will then be created.
        print(f"Info: {answers_file_path} not found. Creating a new file for answers.")
        all_answers = []
    except json.JSONDecodeError:
        # If the file is empty or contains malformed JSON, treat it as empty.
        print(f"Warning: {answers_file_path} is empty or contains invalid JSON. Starting with an empty list.")
        all_answers = []

    # Append the new answer payload to the in-memory list.
    all_answers.append(new_answer_payload)

    try:
        # Write the entire updated list back to the file.
        # 'w' for write mode (overwrites existing content).
        # 'indent=4' makes the JSON file human-readable; remove for marginal performance gain
        # on very large files if readability is not a concern.
        with open(answers_file_path, 'w', encoding='utf-8') as f:
            json.dump(all_answers, f, indent=4)
    except IOError as e:
        # Catch and report potential issues during the file write operation.
        print(f"Error writing to {answers_file_path}: {e}")
        # Re-raise the exception to be handled by the calling FastAPI endpoint,
        # which can then return an appropriate HTTP 500 error.
        raise

    return {"message": "Answer submitted successfully", "answer": new_answer_payload}

# Assume rest of the api.py file continues below this line.
# For example:
# def read_answers(user_id: int):
#     # ... implementation ...
#
# def read_result(user_id: int):
#     # ... implementation ...
