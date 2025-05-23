from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from pydantic import BaseModel

# --- Configuration ---
# NOTE: These values should ideally be loaded from environment variables
# or a dedicated configuration file (e.g., config.py) in a production environment.
# For demonstration, they are hardcoded here.
SECRET_KEY = "your-super-secret-key"  # CHANGE THIS IN PRODUCTION!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class TokenData(BaseModel):
    """
    Pydantic model for JWT token payload.
    Represents the data stored within the JWT.
    """
    user_id: int | None = None # Using | for union type for Python 3.10+
    # You can add more fields as needed, e.g., roles, username, etc.

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Creates a new JWT access token.

    Args:
        data (dict): The payload to encode into the token.
                       Ensure sensitive information is not directly stored.
        expires_delta (Optional[timedelta]): Optional timedelta for token expiration.
                                               If None, defaults to ACCESS_TOKEN_EXPIRE_MINUTES.

    Returns:
        str: The encoded JWT token.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[TokenData]:
    """
    Verifies a JWT token and decodes its payload.

    Args:
        token (str): The JWT token string.

    Returns:
        Optional[TokenData]: The decoded token data if valid, otherwise None.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            return None
        token_data = TokenData(user_id=user_id)
        return token_data
    except JWTError:
        # This exception is raised for various JWT errors (e.g., expired token, invalid signature)
        return None

# Example usage (for testing purposes, not part of actual API)
if __name__ == "__main__":
    # Example: Creating a token for user ID 1
    user_data = {"user_id": 1}
    token = create_access_token(user_data)
    print(f"Generated Token: {token}")

    # Example: Verifying the token
    decoded_data = verify_token(token)
    if decoded_data:
        print(f"Decoded User ID: {decoded_data.user_id}")
    else:
        print("Token verification failed.")

    # Example: Verifying an invalid token
    invalid_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
    decoded_invalid_data = verify_token(invalid_token)
    if decoded_invalid_data:
        print(f"Decoded Invalid User ID: {decoded_invalid_data.user_id}")
    else:
        print("Invalid token verification failed as expected.")
