import base64
import hashlib
import os
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apply_upgrade


def get_auth(monkeypatch):
    users = {}
    db = types.ModuleType('database')
    def create_user(name, email, pw, role):
        users[email] = {'id': len(users)+1, 'full_name': name, 'email': email, 'password_hash': pw, 'role': role}
    db.create_user = create_user
    db.get_user_by_email = lambda email: users.get(email.strip().lower())
    db.get_all_users = lambda: list(users.values())
    monkeypatch.setitem(sys.modules, 'database', db)
    namespace = {'__name__': 'test_upgrade_auth'}
    exec(apply_upgrade.patch_auth('legacy'), namespace)
    return namespace, users


def test_new_user_not_silently_admin(monkeypatch):
    auth, users = get_auth(monkeypatch)
    monkeypatch.delenv('ADMIN_BOOTSTRAP_TOKEN', raising=False)
    ok, _ = auth['register_user']('Student', 'student@example.org', 'correcthorsebattery')
    assert ok and users['student@example.org']['role'] == 'learner'


def test_bootstrap_requires_private_code(monkeypatch):
    auth, users = get_auth(monkeypatch)
    monkeypatch.setenv('ADMIN_BOOTSTRAP_TOKEN', 'a-private-unguessable-token-123')
    ok, _ = auth['register_user']('Bad', 'bad@example.org', 'correcthorsebattery', admin_setup_code='wrong')
    assert not ok
    ok, _ = auth['register_user']('Owner', 'owner@example.org', 'correcthorsebattery', admin_setup_code='a-private-unguessable-token-123')
    assert ok and users['owner@example.org']['role'] == 'admin'
    ok, _ = auth['register_user']('Second', 'second@example.org', 'correcthorsebattery', admin_setup_code='a-private-unguessable-token-123')
    assert not ok


def test_legacy_hash_still_verifies(monkeypatch):
    auth, _ = get_auth(monkeypatch)
    salt = os.urandom(16)
    old_hash = base64.b64encode(salt + hashlib.pbkdf2_hmac('sha256', b'oldpass', salt, 200000)).decode()
    assert auth['verify_password']('oldpass', old_hash)
    assert not auth['verify_password']('wrong', old_hash)
    new_hash = auth['hash_password']('newstrongpassword')
    assert auth['verify_password']('newstrongpassword', new_hash)
    assert not auth['verify_password']('wrong', new_hash)


def test_role_parameter_never_promotes(monkeypatch):
    auth, users = get_auth(monkeypatch)
    ok, _ = auth['register_user']('Student', 'student@example.org', 'correcthorsebattery', role='admin')
    assert ok and users['student@example.org']['role'] == 'learner'
