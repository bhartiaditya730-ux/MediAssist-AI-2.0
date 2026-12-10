"""EmailStr verification test using Pydantic models."""
from pydantic import BaseModel, EmailStr


class TestUserRegister(BaseModel):
    """Test model with proper type annotations for EmailStr validation."""
    name: str
    email: EmailStr
    password: str


# Test 1: Valid email should pass validation
try:
    user = TestUserRegister(
        name="John Doe",
        email="john.doe@example.com",
        password="SecurePass123"
    )
    print(f"[PASS] Valid email accepted: {user.email}")
except Exception as e:
    print(f"[FAIL] Valid email rejected: {e}")

# Test 2: Invalid email should fail validation
try:
    invalid_email_model = TestUserRegister(
        name="Jane Doe",
        email="not-an-email",
        password="AnotherPass123"
    )
    print("[FAIL] Invalid email accepted")
except Exception as e:
    print(f"[PASS] Invalid email rejected correctly")

# Test 3: Real UserRegister model from backend
import sys
sys.path.insert(0, r"D:\python_ml_project")
from backend.models import UserRegister, UserLogin, UserResponse

try:
    registered = UserRegister(
        name="Alice Smith",
        email="alice@example.com",
        password="MyPassword123"
    )
    print(f"[PASS] Backend UserRegister accepts valid email: {registered.email}")
except Exception as e:
    print(f"[FAIL] Backend UserRegister failed: {e}")

try:
    bad_register = UserRegister(
        name="Bob",
        email="bademail",
        password="Short"
    )
    print("[FAIL] Bad email was accepted by UserRegister")
except Exception as e:
    print(f"[PASS] Backend UserRegister rejects bad email")

print("\nAll EmailStr tests complete.")
