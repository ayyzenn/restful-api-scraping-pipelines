"""MongoDB connection - flexible document storage."""
from pymongo import MongoClient
from pymongo.database import Database

from config import settings

client = MongoClient(settings.mongodb_uri)
db: Database = client[settings.mongodb_db]


def get_mongo_db():
    """Returns MongoDB database instance."""
    return db
