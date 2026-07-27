import re


def validate_password_registration(password: str, confirm_password: str) -> tuple[bool, str]:
    """
    Checks if the provided password and confirm password match and meets the strength requirements.

    Args:
        password (str): The password to validate.
        confirm_password (str): The password to confirm.

    Returns:
        tuple[bool, str]: A tuple containing a boolean indicating validity and a message.
    """
    if password != confirm_password:
        return False, "Passwords do not match."
    
    checks = {
        "Length must be between 8 and 16 characters.": 8 <= len(password) <= 16,
        "Must contain at least one uppercase letter.": any(c.isupper() for c in password),
        "Must contain at least one lowercase letter.": any(c.islower() for c in password),
        "Must contain at least one number.": any(c.isdigit() for c in password),
        "Must contain at least one special character.": bool(re.search(r"[!@#\$%\^&\*\(\)_\+\-=\[\]\{\};':\"\\\|,.<>\/?]", password))
    }
    
    errors = "\n".join(msg for msg, passed in checks.items() if not passed)
    
    if errors:
        return False, errors
        
    return True, "Password is valid and matches."

def validate_patient_details(
        full_name: str, phone: str, date_of_birth: str
    ) -> tuple[bool, str]:
    """
    Checks if the patient details provided are valid or not.

    Args:
        full_name (str): Full name of the patient.
        phone (str): Phone number of the patient.
        date_of_birth (str): Date of birth of the patient.
        medical_history (str): Medical history of the patient.
    
    Returns:
        tuple[bool, str]: A tuple containing a boolean
        indicating validity and a message.
    """
    checks = {
        """Full name must start with a letter, must be 2-100 characters long,
        and can only have regular/accented characters
        """: bool(re.fullmatch(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ' \-]{1,99}", full_name)),
        "Phone number must be 10 digits long.": bool(re.fullmatch(r"\d{10}", phone)),
        "Date of birth must be in the format YYYY-MM-DD.": bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_of_birth))
    }

    errors = "\n".join(msg for msg, passed in checks.items() if not passed)

    if errors:
        return False, errors

    return True, "Patient details are valid."

def validate_appointment_details(date: str, cause: str, status: str) -> tuple[bool, str]:
    """
    Checks if the appointment details are valid or not.

    Args:
        date (str): Date of the appointment.
        cause (str): Cause of the appointment.
        status (str): Status of the appointment.
    
    Returns:
        tuple[bool, str]: A tuple containing a boolean
        indicating validity and a message.
    """
    checks = {
        "Date must be in the format YYYY-MM-DD.": re.fullmatch(r"\d{4}-\d{2}-\d{2}", date),
        "Cause must be 0-255 characters long.": 0 <= len(cause) <= 255,
        "Status must be 2-100 characters long.": status in ["Scheduled", "Completed", "Cancelled"]
    }

    errors = "\n".join(msg for msg, passed in checks.items() if not passed)

    if errors:
        return False, errors

    return True, "Appointment details are valid."