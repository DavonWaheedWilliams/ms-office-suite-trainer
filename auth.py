"""Password authentication and secure first-administrator setup."""
import os
import hmac
import hashlib
import base64
from database import create_user, get_user_by_email, get_all_users

# OFFICE_TRAINER_2026_UPGRADE
ITERATIONS = 600_000


def hash_password(password):
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${base64.b64encode(salt + key).decode('ascii')}"


def verify_password(password, stored_hash):
    try:
        if stored_hash.startswith("pbkdf2_sha256$"):
            algorithm, iterations, encoded = stored_hash.split("$", 2)
            rounds = int(iterations)
            if rounds < 1 or rounds > 2_000_000:
                return False
        else:
            # Backward compatibility for hashes created in the original trainer.
            encoded = stored_hash
            rounds = 200_000
        raw = base64.b64decode(encoded, validate=True)
        if len(raw) != 48:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), raw[:16], rounds)
        # Old implementation stripped surrounding spaces when storing passwords.
        if hmac.compare_digest(raw[16:], actual):
            return True
        if not stored_hash.startswith("pbkdf2_sha256$"):
            old = hashlib.pbkdf2_hmac("sha256", password.strip().encode("utf-8"), raw[:16], rounds)
            return hmac.compare_digest(raw[16:], old)
        return False
    except (ValueError, TypeError):
        return False


def _bootstrap_token():
    token = os.environ.get("ADMIN_BOOTSTRAP_TOKEN", "")
    try:
        import streamlit as st
        token = st.secrets.get("ADMIN_BOOTSTRAP_TOKEN", token)
    except Exception:
        # Streamlit secrets may be unavailable in local runs.
        pass
    return str(token).strip()


def register_user(full_name, email, password, role="learner", admin_setup_code=""):
    name = full_name.strip()
    email = email.strip().lower()
    if not name:
        return False, "Full name is required."
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return False, "Enter a valid email address."
    if len(password) < 12:
        return False, "Use a password with at least 12 characters."
    if get_user_by_email(email):
        return False, "An account with this email already exists."
    users = get_all_users()
    has_admin = any(u["role"] == "admin" for u in users)
    code = str(admin_setup_code or "")
    if code:
        token = _bootstrap_token()
        if has_admin:
            return False, "Administrator already configured. Ask an administrator to assign your role."
        if len(token) < 20 or not hmac.compare_digest(code, token):
            return False, "Administrator setup code is invalid or not configured."
        assigned_role = "admin"
    else:
        # Never grant administrator access automatically to a public registration.
        assigned_role = "learner"
    try:
        create_user(name, email, hash_password(password), assigned_role)
    except Exception:
        return False, "Registration failed. Confirm the email is unused and try again."
    return True, ("Administrator account created." if assigned_role == "admin" else "Learner account created.")


def login_user(email, password):
    user = get_user_by_email(email)
    if user is None or not verify_password(password, user["password_hash"]):
        return None, "Email or password is incorrect."
    return user, "Login successful."
