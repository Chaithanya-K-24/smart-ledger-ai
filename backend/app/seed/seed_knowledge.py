from app.database import db
import json

with open("app/seed/knowledge_documents.json") as f:

    docs = json.load(f)

db.knowledge_documents.insert_many(docs)

print("Knowledge documents inserted")