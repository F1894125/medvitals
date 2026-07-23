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