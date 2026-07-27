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

def create_new_staff_member(username: str, password: str, role: str) -> tuple[bool, str]:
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
                "SELECT staff_id FROM staff WHERE username = %s;", (username,)
            )

            if cur.fetchone():
                logger.warning(f"Staff member '{username}' already exists, creation aborted.")
                return False, f"Staff member '{username}' already exists, creation aborted."

            password_hash = hash_password(password)
            cur.execute(
                "INSERT INTO staff (username, password_hash, role) VALUES (%s, %s, %s);",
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
            cur.execute("""
                SELECT patient_id, full_name, phone, date_of_birth
                FROM patients
                ORDER BY full_name ASC;
            """)
            patients = cur.fetchall()
            logger.info(f"Successfully fetched {len(patients)} patients.")
            return patients

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error loading patients: {e}")
        return None

    finally:
        conn.close()
        logger.info("Database connection closed post patient fetch.")

def get_patient_by_id(patient_id: str) -> tuple|None:
    """
    Retrieves details of a patient.
    
    Args:
        patient_id (str): The ID of the patient to retrieve.
    
    Returns:
        tuple | None: A tuple containing patient details if
        a match is found, otherwise None.
    """
    logger.info(f"Fetching patient with ID {patient_id} from the database...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, patient fetch aborted.")
        return None
    logger.info("Database connection successful, fetching patient...")

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM patients WHERE patient_id = %s;",
                (int(patient_id),)
            )
            patient = cur.fetchone()

            if patient:
                logger.info(f"Successfully fetched patient with ID {patient_id}.")
                return patient
            else:
                logger.warning(f"Patient with ID {patient_id} not found.")
                return None

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error loading patient: {e}")
        return None

    finally:
        conn.close()
        logger.info("Database connection closed post patient fetch.")

def add_patient(full_name: str, phone: str, date_of_birth: str, medical_history: str = "") -> tuple[bool, str]:
    """
    Adds a new patient to the database.

    Args:
        name (str): Full name of the patient.
        phone (str): Phone number of the patient.
        date_of_birth (str): Date of birth of the patient.
        medical_history (str): Medical history of the patient.
    
    Returns:
        tuple[bool, str]: (Success status, Result message)
    """
    logger.info(f"Adding new patient '{full_name}' to the database...")
    conn = get_connection()

    if not conn:
        logger.error("Database connection failed, patient addition aborted.")
        return False, "Database connection failed, patient addition aborted."
    logger.info("Database connection successful, adding new patient...")

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT patient_id FROM patients WHERE phone = %s;", (phone,)
            )

            if cur.fetchone():
                logger.warning(f"Patient with phone '{phone}' already exists, addition aborted.")
                return False, f"Patient with phone '{phone}' already exists, addition aborted."

            if medical_history == "":
                cur.execute(
                    "INSERT INTO patients (full_name, phone, date_of_birth) VALUES (%s, %s, %s);",
                    (full_name, phone, date_of_birth)
                )
            else:
                cur.execute(
                    "INSERT INTO patients (full_name, phone, date_of_birth, medical_history) VALUES (%s, %s, %s, %s);",
                    (full_name, phone, date_of_birth, medical_history)
                )
            conn.commit()
            logger.info(f"Successfully added new patient '{full_name}'.")
            return True, f"Successfully added new patient '{full_name}'."

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error adding new patient: {e}")
        return False, f"Error adding new patient: {e}"

    finally:
        conn.close()
        logger.info("Database connection closed post patient addition.")

def update_patient(patient_id: str, **kwargs) -> tuple[bool, str]:
    """
    Updates a patient in the database.

    Args:
        patient_id (str): The ID of the patient to update.
        **kwargs: Keyword arguments representing the fields to update.
    
    Returns:
        tuple[bool, str]: (Success status, Result message)
    """
    logger.info(f"Updating patient with ID {patient_id}...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, patient update aborted.")
        return False, "Database connection failed, patient update aborted."
    logger.info("Database connection successful, updating patient...")

    try:
        with conn.cursor() as cur:
            set_str = ", ".join([f"{key} = %s" for key in kwargs])
            cur.execute(
                "UPDATE patients SET " + set_str + " WHERE patient_id = %s;",
                tuple(kwargs.values()) + (int(patient_id),)
            )
            conn.commit()
            logger.info(f"Successfully updated patient with ID {patient_id}.")
            return True, "Successfully updated patient."
        
    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error updating patient: {e}")
        return False, f"Error updating patient: {e}"

    finally:
        conn.close()
        logger.info("Database connection closed post patient update.")

def delete_patient(patient_id: str) -> tuple[bool, str]:
    """
    Deletes a patient from the database.

    Args:
        patient_id (int): The ID of the patient to delete.
    
    Returns:
        tuple[bool, str]: (Success status, Result message)
    """
    logger.info(f"Deleting patient with ID {patient_id} from the database...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, patient deletion aborted.")
        return False, "Database connection failed, patient deletion aborted."
    logger.info("Database connection successful, deleting patient...")

    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM patients WHERE patient_id = %s;",
                (int(patient_id),)
            )
            conn.commit()
            logger.info(f"Successfully deleted patient with ID {patient_id}.")
            return True, "Successfully deleted patient."

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error deleting patient: {e}")
        return False, f"Error deleting patient: {e}"

    finally:
        conn.close()
        logger.info("Database connection closed post patient deletion.")

def get_all_appointments() -> list|None:
    """
    Fetches all appointments for the dashboard.

    Returns:
        list[tuple] | None: A list of tuples containing appointment details.
    """
    logger.info("Fetching all appointments from the database...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, appointment fetch aborted.")
        return None
    logger.info("Database connection successful, fetching appointments...")

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT a.appointment_id, p.full_name, a.appointment_date::DATE, a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                ORDER BY a.appointment_date DESC;
            """)
            appointments = cur.fetchall()
            logger.info(f"Successfully fetched {len(appointments)} appointments.")
            return appointments

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error loading appointments: {e}")
        return None

    finally:
        conn.close()
        logger.info("Database connection closed post appointment fetch.")

def get_appointment_by_id(appointment_id: str) -> tuple|None:
    """
    Retrieves details of an appointment.

    Args:
        appointment_id (int): The ID of the appointment to retrieve.

    Returns:
        tuple | None: A tuple containing appointment details if
        a match is found, otherwise None.
    """
    logger.info(f"Fetching appointment with ID {appointment_id} from the database...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, appointment fetch aborted.")
        return
    logger.info("Database connection successful, fetching appointment...")

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT a.appointment_id, p.patient_id, a.appointment_date, a.cause, a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                WHERE a.appointment_id = %s;
            """, (int(appointment_id),))
            appointment = cur.fetchone()

            if appointment:
                logger.info(f"Successfully fetched appointment with ID {appointment_id}.")
                return appointment

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error loading appointment: {e}")
        return

    finally:
        conn.close()
        logger.info("Database connection closed post appointment fetch.")

def add_appointment(patient_id: str, appointment_date: str, cause: str, status: str = "Scheduled") -> tuple[bool, str]:
    """
    Adds a new appointment to the database.

    Args:
        patient_id (int): The ID of the patient associated with the appointment.
        appointment_date (str): The date and time of the appointment.
        cause (str): The reason for the appointment.
        status (str, optional): The status of the appointment. Defaults to "Scheduled".
    
    Returns:
        tuple[bool, str]: (Success status, Result message)
    """
    logger.info("Adding new appointment to the database...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, appointment addition aborted.")
        return False, "Database connection failed, appointment addition aborted."
    logger.info("Database connection successful, adding new appointment...")

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO appointments (patient_id, appointment_date, cause, status)
                VALUES (%s, %s, %s, %s);
            """, (int(patient_id), appointment_date, cause, status))
            conn.commit()
            logger.info("Successfully added new appointment.")
            return True, "Successfully added new appointment."

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error adding new appointment: {e}")
        return False, f"Error adding new appointment: {e}"

    finally:
        conn.close()
        logger.info("Database connection closed post appointment addition.")

def update_appointment(appointment_id: str, **kwargs) -> tuple[bool, str]:
    """
    Updates an existing appointment in the database.

    Args:
        appointment_id (int): The ID of the appointment to update.
        **kwargs: Keyword arguments representing the fields to update.
    
    Returns:
        tuple[bool, str]: (Success status, Result message)
    """
    logger.info(f"Updating appointment with ID {appointment_id} in the database...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, appointment update aborted.")
        return False, "Database connection failed, appointment update aborted."
    logger.info("Database connection successful, updating appointment...")

    try:
        with conn.cursor() as cur:
            set_str = ", ".join([f"{key} = %s" for key in kwargs.keys()])
            # kwargs have been used to account for the case that not all the fields
            # would be necessarily updated every time.
            cur.execute(
                "UPDATE appointments SET " + set_str + " WHERE appointment_id = %s;",
                tuple(kwargs.values()) + (int(appointment_id),)
            )
            conn.commit()
            logger.info(f"Successfully updated appointment with ID {appointment_id}.")
            return True, "Successfully updated appointment."

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error updating appointment: {e}")
        return False, f"Error updating appointment: {e}"

    finally:
        conn.close()
        logger.info("Database connection closed post appointment update.")

def delete_appointment(appointment_id: str) -> tuple[bool, str]:
    """
    Deletes an existing appointment from the database.

    Args:
        appointment_id (int): The ID of the appointment to delete.
    
    Returns:
        tuple[bool, str]: (Success status, Result message)
    """
    logger.info(f"Deleting appointment with ID {appointment_id} from the database...")
    conn = get_connection()

    if conn is None:
        logger.error("Database connection failed, appointment deletion aborted.")
        return False, "Database connection failed, appointment deletion aborted."
    logger.info("Database connection successful, deleting appointment...")

    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM appointments WHERE appointment_id = %s;",
                (int(appointment_id),)
            )
            conn.commit()
            logger.info(f"Successfully deleted appointment with ID {appointment_id}.")
            return True, "Successfully deleted appointment."

    except (psycopg2.Error, Exception) as e:
        logger.error(f"Error deleting appointment: {e}")
        return False, f"Error deleting appointment: {e}"

    finally:
        conn.close()
        logger.info("Database connection closed post appointment deletion.")