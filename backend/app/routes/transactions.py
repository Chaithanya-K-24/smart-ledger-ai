from fastapi import APIRouter
from app.database import db

router = APIRouter()

@router.get("/transaction-histories")
def get_transactions():

    transactions = list(
        db.transaction_histories.find({}, {"_id": 0})
    )

    return transactions