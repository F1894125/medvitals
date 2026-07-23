import hashlib
import psycopg2
from .connection import get_connection
from utils.logger import setup_logger


logger = setup_logger("operations")

def hash_password(password: str) -> str:
    """
    Returns a SHA-256 hash of the given password.

    Args:
        password (str): The password to hash.

    Returns:
        str: The hashed password as a hexadecimal string.
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def verify_login(username: str, password: str) -> str|None:
    """
    Checks received credentials against the database.

    Args:
        username (str): Input username.
        password (str): Plain-string password to verify.

    Returns:
        str | None: The user role if successful, else None.
    """
    logger.info(f"Attempting login for user '{username}'...")
    password_hash = hash_password(password)
    conn = get_connection()

    if not conn:
        logger.error("Database connection failed, login verification aborted.")
        return None
    logger.info("Database connection successful, verifying credentials...")

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT role FROM staff WHERE username = %s AND password_hash = %s",
                (username, password_hash)
            )
            result = cur.fetchone()

            if result:
                logger.info(f"Login for user '{username}' successful, role: '{result[0]}'.")
                return result[0]
            else:
                logger.warning(f"Login for user '{username}' failed, invalid credentials.")
                return None

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error during login: {e}")
        return None

    finally:
        conn.close()
        logger.info("Database connection closed post login.")

def create_new_staff_member(username, password, role) -> tuple[bool, str]:
    """
    Creates a new staff member in the database.

    Args:
        username (str): Username of the new staff member.
        password (str): Password of the new staff member.
        role (str): Role ('Doctor', 'Nurse', or 'Receptionist').
    
    Returns:
        tuple[bool, str]: (Success status, Result message)
    """
    logger.info(f"Creating new staff member '{username}'...")
    conn = get_connection()

    if not conn:
        logger.error("Database connection failed, staff creation aborted.")
        return False, "Database connection failed, staff creation aborted."
    logger.info("Database connection successful, creating new staff member...")

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT staff_id FROM staff WHERE username = %s", (username,)
            )

            if cur.fetchone():
                logger.warning(f"Staff member '{username}' already exists, creation aborted.")
                return False, f"Staff member '{username}' already exists, creation aborted."

            password_hash = hash_password(password)
            cur.execute(
                "INSERT INTO staff (username, password_hash, role) VALUES (%s, %s, %s)",
                (username, password_hash, role)
            )
            conn.commit()
            logger.info(f"Successfully created new staff member '{username}'.")
            return True, f"Successfully created new staff member '{username}'."

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error creating new staff member: {e}")
        return False, f"Error creating new staff member: {e}"

    finally:
        conn.close()
        logger.info("Database connection closed post staff creation.")

def get_all_patients() -> list|None:
    """
    Fetches all patients for the dashboard.

    Returns:
        list[tuple] | None: A list of tuples containing patient_id, full_name, and phone.
    """
    logger.info("Fetching all patients from the database...")
    conn = get_connection()

    if not conn:
        logger.error("Database connection failed, patient fetch aborted.")
        return None
    logger.info("Database connection successful, fetching patients...")
    
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT patient_id, full_name, phone FROM patients ORDER BY full_name ASC")
            patients = cur.fetchall()
            logger.info(f"Successfully fetched {len(patients)} patients.")
            return patients

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error loading patients: {e}")
        return None

    finally:
        conn.close()
        logger.info("Database connection closed post patient fetch.")