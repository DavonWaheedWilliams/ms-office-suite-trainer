import os
import hmac
import hashlib
import base64
from database import create_user, get_user_by_email, get_all_users


def hash_password(password):
    password = password.strip()
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return base64.b64encode(salt + key).decode("utf-8")


def verify_password(password, stored_hash):
    try:
        password = password.strip()
        decoded = base64.b64decode(stored_hash.encode("utf-8"))
        salt = decoded[:16]
        stored_key = decoded[16:]
        new_key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
        return hmac.compare_digest(stored_key, new_key)
    except Exception:
        return False


def register_user(full_name, email, password, role="learner"):
    if not full_name.strip():
        return False, "Full name is required."
    if "@" not in email or "." not in email:
        return False, "Enter a valid email address."
    if len(password.strip()) < 8:
        return False, "Password must contain at least 8 characters."

    existing = get_user_by_email(email)
    if existing:
        return False, "An account with this email already exists."

    users = get_all_users()
    final_role = "admin" if len(users) == 0 else role
    create_user(full_name, email, hash_password(password), final_role)
    if final_role == "admin":
        return True, "First account created as Admin. You can log in now."
    return True, "Account created. You can log in now."


def login_user(email, password):
    user = get_user_by_email(email)
    if not user:
        return None, "No account found with this email."
    if not verify_password(password, user["password_hash"]):
        return None, "Incorrect password."
    return user, "Login successful."
