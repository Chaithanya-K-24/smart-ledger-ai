from app.database import db
from app.utils.password import hash_password

staff_data = {
    "id": "staff_001",
    "firstName": "Staff",
    "lastName": "One",
    "email": "staff.one@example.com",
    "password": hash_password("123456"),
    "role": "staff",
    "status": "active",
    "clubId": "club_001"
}

db.staff.insert_one(staff_data)

print("Staff inserted successfully")