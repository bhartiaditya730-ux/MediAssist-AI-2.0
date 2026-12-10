"""
Authentication Services Module

This module handles password hashing and verification.
It uses bcrypt for secure password storage.

How it works:
1. Passwords are hashed using bcrypt before storage
2. During login, entered password is verified against stored hash
3. Plaintext passwords are never stored in the database
4. Bcrypt automatically generates and stores salt for each password
"""

import bcrypt


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.

    Args:
        password: Plaintext password to hash

    Returns:
        String: Bcrypt hash with automatically generated salt
    """
    # Generate bcrypt hash with default work factor
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    # Return as string (decode bytes to str)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its bcrypt hash.

    Args:
        plain_password: Plaintext password entered by user
        hashed_password: Bcrypt hash from database

    Returns:
        bool: True if password matches, False otherwise
    """
    try:
        # Compare plain password with stored hash
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False