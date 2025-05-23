import os

SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-key") # TODO: Change this to a strong, randomly generated key in production
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 15)) # 15 minutes for access tokens
