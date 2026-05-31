from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000,
                     connectTimeoutMS=3000, socketTimeoutMS=3000)

db = client[DB_NAME]

items_collection = db["items"]


def is_mongo_available():
    try:
        client.admin.command('ping')
        return True
    except Exception:
        return False
