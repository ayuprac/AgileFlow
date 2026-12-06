
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserRegister, UserRole

from app.core.security import (
    hash_password,
    verify_password
)


# Find user by email
def get_user_by_email(
    db: Session,
    email: str
):

    statement = select(User).where(
        User.email == email
    )

    return db.scalar(statement)


# Find user by ID
def get_user_by_id(
    db: Session,
    user_id: uuid.UUID
):

    statement = select(User).where(
        User.id == user_id
    )

    return db.scalar(statement)


# Register a new user
def create_user(
    db: Session,
    user_data: UserRegister
):

    existing_user = get_user_by_email(
        db,
        user_data.email
    )

    if existing_user:
        raise ValueError("Email already registered")

    hashed_password = hash_password(
        user_data.password
    )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hashed_password,
        role=UserRole.DEVELOPER.value
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# Authenticate a user
def authenticate_user(
    db: Session,
    email: str,
    password: str
):

    user = get_user_by_email(db, email)

    if not user:
        return None

    if not verify_password(
        password,
        user.password_hash
    ):
        return None

    if not user.is_active:
        return None

    return user


# Update user profile
def update_user_profile(
    db: Session,
    user: User,
    name: str
):

    user.name = name

    db.commit()
    db.refresh(user)

    return user


# Update user role
def update_user_role(
    db: Session,
    user: User,
    role: UserRole
):

    user.role = role.value

    db.commit()
    db.refresh(user)

    return user
