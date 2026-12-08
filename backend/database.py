
"""
ZoomIntern - MongoDB Database Manager

Centralized asynchronous MongoDB connection management.
Uses Motor, which is already present in backend/requirements.txt.

This module does not connect to MongoDB merely by being imported.
The application must call connect_to_mongo() during startup.
"""

import logging
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from config import settings

logger = logging.getLogger("zoomintern.database")


class DatabaseManager:
    """Owns the MongoDB client and database connection."""

    def __init__(self) -> None:
        self.client: Optional[AsyncIOMotorClient] = None
        self.database: Optional[AsyncIOMotorDatabase] = None

    async def connect(self) -> None:
        """Create the MongoDB client and verify the connection."""

        if self.client is not None and self.database is not None:
            return

        if not settings.mongo_url:
            raise RuntimeError(
                "MONGO_URL is missing. Configure it in the backend environment."
            )

        if not settings.db_name:
            raise RuntimeError(
                "DB_NAME is missing. Configure it in the backend environment."
            )

        try:
            self.client = AsyncIOMotorClient(
                settings.mongo_url,
                serverSelectionTimeoutMS=10000,
                connectTimeoutMS=10000,
                socketTimeoutMS=20000,
                retryWrites=True,
            )

            # Verify that MongoDB is reachable.
            await self.client.admin.command("ping")

            self.database = self.client[settings.db_name]

            logger.info(
                "MongoDB connection established successfully. Database: %s",
                settings.db_name,
            )

        except Exception:
            logger.exception("Could not connect to MongoDB.")

            if self.client is not None:
                self.client.close()

            self.client = None
            self.database = None

            raise

    async def close(self) -> None:
        """Close the MongoDB client during application shutdown."""

        if self.client is not None:
            self.client.close()

        self.client = None
        self.database = None

        logger.info("MongoDB connection closed.")

    def get_database(self) -> AsyncIOMotorDatabase:
        """Return the active database connection."""

        if self.database is None:
            raise RuntimeError(
                "Database is not connected. "
                "Call connect_to_mongo() during application startup first."
            )

        return self.database

    async def health_check(self) -> bool:
        """Check whether MongoDB is responding."""

        if self.client is None:
            return False

        try:
            await self.client.admin.command("ping")
            return True
        except Exception:
            logger.exception("MongoDB health check failed.")
            return False


# One shared manager for the application.
database_manager = DatabaseManager()


async def connect_to_mongo() -> None:
    """Connect to MongoDB."""

    await database_manager.connect()


async def close_mongo_connection() -> None:
    """Close MongoDB connection."""

    await database_manager.close()


def get_database() -> AsyncIOMotorDatabase:
    """Get the currently connected database."""

    return database_manager.get_database()


async def check_database_health() -> bool:
    """Return the MongoDB connection health."""

    return await database_manager.health_check()
