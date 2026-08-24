from pymongo import MongoClient
from app.config import DATABASE_URL, DATABASE_NAME

client = MongoClient(DATABASE_URL)

db = client[DATABASE_NAME]