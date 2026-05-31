"""MongoDB client connection module."""

import os
import logging

from typing import Optional

from dotenv import load_dotenv
from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase

load_dotenv()

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """creates a connection to the MongoDB database"""

    _client: Optional[AsyncMongoClient] = None
    DB_URL = os.getenv("DB_URL")

    @classmethod
    def connect(cls) -> None:
        """initializes the MongoDB client connection"""
        if cls._client is None:
            logger.info("Initializing MongoDB client")
            cls._client = AsyncMongoClient(
                cls.DB_URL, retryWrites=True, retryReads=True, serverSelectionTimeoutMs=5000, connectTimeoutMS=10000, maxPoolSize=10
            )

    @classmethod
    async def close(cls) -> None:
        """closes the MongoDB client connection"""
        if cls._client is not None:
            logger.info("Closing MongoDB client")
            await cls._client.close()
            cls._client = None

    @classmethod
    def get_database(cls, database_name: str) -> AsyncDatabase:
        """retrieves the MongoDB database instance"""
        cls.connect()

        if cls._client is None:
            raise RuntimeError("MongoDB client is not initialized")

        client: AsyncMongoClient = cls._client
        return client.get_database(database_name)


def get_database() -> AsyncDatabase:
    """Dependency to get MongoDB client instance"""

    db_name = os.getenv("DB_NAME")
    if not db_name:
        raise ValueError("DB_NAME environment variable is not set")
    return DatabaseConnection.get_database(db_name)
