from datetime import datetime, timedelta
from jose import jwt
from dotenv import load_dotenv
import os
from typing import Dict

load_dotenv()

KEY = os.getenv("SECRET_KEY")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

def create_access_token(data: Dict):

    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update(
        {
            "exp":expire
        }
    )

    encoded_jwt = jwt.encode(
        to_encode,
        KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt