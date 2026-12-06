
import uuid

import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.core.enums import UserRole
from app.models.user import User
from app.services.auth_service import get_user_by_id


# Defines HTTP Bearer authentication for Swagger
#bearer_scheme = HTTPBearer()
bearer_scheme = HTTPBearer(auto_error=False)


# Validate JWT and retrieve the logged-in user
def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db)
) -> User:

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = credentials.credentials

    unauthorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:

        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            issuer=settings.JWT_ISSUER,
            options={
                "require": ["sub", "exp", "iat", "iss"]
            }
        )

        if payload.get("type") != "access":
            raise unauthorized_error

        user_id = uuid.UUID(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise unauthorized_error

    user = get_user_by_id(db, user_id)

    if user is None or not user.is_active:
        raise unauthorized_error

    return user


# Role-based authorization
def require_roles(*allowed_roles: UserRole):

    def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:

        if current_user.role not in [
            role.value for role in allowed_roles
        ]:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action"
            )

        return current_user

    return role_checker
