from app.database import db
import json

with open("app/seed/members.json") as f:

    members = json.load(f)

db.members.insert_many(members)

print("Members inserted successfully")