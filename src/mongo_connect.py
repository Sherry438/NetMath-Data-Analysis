"""Connect to the NetMath MongoDB through an SSH tunnel that is already open.

    127.0.0.1:27019 -> SSH tunnel -> NetMath MongoDB

Requires authorized access; credentials are read from .env.

    from src.mongo_connect import get_db
    db = get_db()
"""

import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.database import Database

load_dotenv()


def get_client() -> MongoClient:
    host = os.getenv("MONGO_HOST", "127.0.0.1")
    port = os.getenv("MONGO_PORT", "27019")
    user = os.getenv("MONGO_USER", "")
    password = os.getenv("MONGO_PASSWORD", "")
    auth_source = os.getenv("MONGO_AUTH_SOURCE", "admin")

    if user and password:
        uri = (
            f"mongodb://{quote_plus(user)}:{quote_plus(password)}"
            f"@{host}:{port}/?authSource={auth_source}"
        )
    else:
        uri = f"mongodb://{host}:{port}/"

    # A large download can fill the tunnel, so allow new connections time to get through.
    return MongoClient(uri, serverSelectionTimeoutMS=30000)


def get_db() -> Database:
    """Return the project database. Connects lazily: a closed tunnel only fails on the first query."""
    return get_client()[os.getenv("MONGO_DB", "nexus")]


if __name__ == "__main__":
    db = get_db()
    print(f"connected to db: {db.name!r}")
    print("collections:", db.list_collection_names())
