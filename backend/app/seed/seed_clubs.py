from app.database import db

club = {

    "id": "club_001",

    "title": "Sample Club",

    "phone": "9000000000",

    "status": "active"
}

db.clubs.update_one(
    {"id": club["id"]},
    {"$set": club},
    upsert=True
)

print("Club inserted successfully")