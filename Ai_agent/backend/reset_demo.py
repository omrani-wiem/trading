#!/usr/bin/env python
"""Reset demo user password"""

from sqlalchemy.orm import Session
from app.config.database import SessionLocal, engine, Base
from app.models.models import User
from app.services.auth_service import AuthService

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Find or create demo user
user = db.query(User).filter(User.username == "demo").first()

if user:
    print(f"✅ Found user: {user.username}")
    user.hashed_password = AuthService.get_password_hash("demo1234")
    db.commit()
    print("✅ Password reset to: demo1234")
else:
    print("❌ User not found, creating new user...")
    hashed_pwd = AuthService.get_password_hash("demo1234")
    new_user = User(
        username="demo",
        email="demo@example.com",
        full_name="Demo User",
        hashed_password=hashed_pwd,
        is_active=True,
        is_verified=True,
        kyc_verified=True,
        account_balance=10000.0,
        available_balance=10000.0
    )
    db.add(new_user)
    db.commit()
    print("✅ User created: demo / demo1234")

db.close()
