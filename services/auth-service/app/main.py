
# from fastapi import FastAPI, HTTPException
# from sqlalchemy import text
# from sqlalchemy.exc import SQLAlchemyError

# from app.config import settings
# from app.database import engine


# app = FastAPI(
#     title="AgileFlow - Authentication Service",
#     description="Handles user registration, login and JWT authentication.",
#     version="1.0.0"
# )


# @app.get("/", tags=["Health"])
# def root():

#     return {
#         "message": "Welcome to AgileFlow Authentication Service",
#         "service": settings.SERVICE_NAME
#     }


# @app.get("/health", tags=["Health"])
# def health_check():

#     try:
#         with engine.connect() as connection:
#             connection.execute(text("SELECT 1"))

#         return {
#             "service": settings.SERVICE_NAME,
#             "status": "healthy",
#             "database": "connected"
#         }

#     except SQLAlchemyError:
#         raise HTTPException(
#             status_code=503,
#             detail="Database connection failed"
#         )


from fastapi import FastAPI, HTTPException

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import engine

from app.routes import auth, users


app = FastAPI(
    title="AgileFlow - Authentication Service",
    description="""
    Authentication and User Management Microservice.

    Features:
    - User registration
    - User login
    - JWT authentication
    - User profile management
    - Role-based authorization
    """,
    version="1.0.0"
)


# Register authentication routes
app.include_router(auth.router)

# Register user management routes
app.include_router(users.router)


@app.get("/", tags=["Health"])
def root():

    return {
        "message": "Welcome to AgileFlow Authentication Service",
        "service": settings.SERVICE_NAME
    }


@app.get("/health", tags=["Health"])
def health_check():

    try:

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "service": settings.SERVICE_NAME,
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
