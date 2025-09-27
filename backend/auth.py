import json
from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from db import query, execute


def admin_required(fn):
    """Decorator to require admin privileges for a route"""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        identity_str = get_jwt_identity()  # this is a JSON string
        identity = json.loads(identity_str)  # decode to dict
        if not identity.get('is_admin'):
            return jsonify({'msg': 'admin required'}), 403
        return fn(*args, **kwargs)
    return wrapper


def get_current_user():
    """Helper function to get current user from JWT token"""
    identity_str = get_jwt_identity()
    return json.loads(identity_str)


def validate_team_id(team_id):
    """Validate that team_id is 1 or 2"""
    if team_id is not None:
        try:
            team_id = int(team_id)
            if team_id not in [1, 2]:
                return False, "team_id must be 1 or 2"
        except (ValueError, TypeError):
            return False, "team_id must be a valid number (1 or 2)"
    return True, team_id


def create_user_account(username, password, team_id=None, is_admin=False):
    """Create a new user account with validation"""
    # Check if username already exists
    existing = query('SELECT id FROM users WHERE username=%s', (username,), one=True)
    if existing:
        return False, "username already exists"
    
    # Validate team_id if provided
    is_valid, result = validate_team_id(team_id)
    if not is_valid:
        return False, result
    team_id = result
    
    # Create user
    pw_hash = generate_password_hash(password)
    execute(
        'INSERT INTO users (username, password_hash, team_id, is_admin) VALUES (%s,%s,%s,%s)',
        (username, pw_hash, team_id, is_admin)
    )
    return True, "user created successfully"


def authenticate_user(username, password):
    """Authenticate user and return user data if valid"""
    user = query(
        'SELECT id, username, password_hash, is_admin, team_id FROM users WHERE username=%s', 
        (username,), 
        one=True
    )
    
    if not user:
        return False, "invalid credentials"
    
    if not check_password_hash(user['password_hash'], password):
        return False, "invalid credentials"
    
    return True, {
        'id': user['id'],
        'username': user['username'],
        'is_admin': user['is_admin'],
        'team_id': user['team_id']
    }
