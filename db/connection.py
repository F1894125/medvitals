import os
import sys
import psycopg2
from decouple import Config, RepositoryEnv, config
from utils.logger import setup_logger


logger = setup_logger("connection")

def resolve_env_path() -> str:
    """
    Resolves the path to the .env file
    based on the current environment.

    Returns:
        str: The path to the .env file.
    """
    if hasattr(sys, '__pyinstaller__'):
        logger.info("Detected PyInstaller environment.")
        base_path = sys._MEIPASS
        logger.info(f"Base path: {base_path}")
        return os.path.join(base_path, ".env")
    logger.info("Not in PyInstaller environment.")
    return '.env'

env_path = resolve_env_path()
if os.path.exists(env_path):
    env_config = Config(RepositoryEnv(env_path))
    logger.info("Loaded environment variables from .env file.")
else:
    env_config = config
    logger.info("Loaded environment variables from environment variables.")

def get_connection()-> psycopg2.extensions.connection|None:
    """
    Establishes and returns a connection to the PostgreSQL database.

    Returns:
        psycopg2.extensions.connection | None: A psycopg2 connection
        object upon success, None otherwise.
    """
    logger.info("Attempting to connect to the database...")
    try:
        conn = psycopg2.connect(
            host=env_config('DB_HOST'),
            port=env_config('DB_PORT'),
            dbname=env_config('DB_NAME'),
            user=env_config('DB_USER'),
            password=env_config('DB_PASSWORD')
        )
        logger.info("Database connection successful.")
        return conn
    
    except psycopg2.Error as e:
        logger.error(f"Database connection failed: {e}")
        print(f"Database connection failed: {e}")
        return None