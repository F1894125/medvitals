import psycopg2
from decouple import config
from utils.logger import setup_logger


logger = setup_logger("connection")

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
            host=config('DB_HOST'),
            port=config('DB_PORT'),
            dbname=config('DB_NAME'),
            user=config('DB_USER'),
            password=config('DB_PASSWORD')
        )
        logger.info("Database connection successful.")
        return conn
    
    except psycopg2.Error as e:
        logger.error(f"Database connection failed: {e}")
        print(f"Database connection failed: {e}")
        return None