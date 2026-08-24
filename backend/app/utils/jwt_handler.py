import jwt
from datetime import datetime, timedelta
from app.config import JWT_SECRET

def create_token(data: dict):

    payload = data.copy()

    payload["exp"] = datetime.utcnow() + timedelta(days=1)

    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    return token