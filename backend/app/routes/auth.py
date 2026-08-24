from fastapi import APIRouter, HTTPException
from app.database import db
from app.utils.password import verify_password
from app.utils.jwt_handler import create_token

router = APIRouter()

@router.post("/auth/login")
def login(data: dict):

    email = data.get("email")
    password = data.get("password")

    # Find staff using email
    staff = db.staff.find_one({"email": email})

    # Email check
    if not staff:
        raise HTTPException(
            status_code=401,
            detail="Invalid Email"
        )

    # Password check
    valid_password = verify_password(
        password,
        staff["password"]
    )

    if not valid_password:
        raise HTTPException(
            status_code=401,
            detail="Invalid Password"
        )

    # Create JWT token
    token = create_token({
        "staffId": staff["id"],
        "clubId": staff["clubId"]
    })

    # Return response
    return {
        "token": token,
        "staff": {
            "id": staff["id"],
            "firstName": staff["firstName"],
            "role": staff["role"],
            "clubId": staff["clubId"]
        }
    }