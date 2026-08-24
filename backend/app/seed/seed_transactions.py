from app.database import db
import json

with open("app/seed/transactions.json") as f:

    transactions = json.load(f)

db.transaction_histories.insert_many(transactions)

print("Transactions inserted successfully")