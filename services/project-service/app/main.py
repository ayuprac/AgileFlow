
# from fastapi import FastAPI, HTTPException
# from sqlalchemy import text
# from sqlalchemy.exc import SQLAlchemyError

# from app.config import settings
# from app.database import engine


# app = FastAPI(
#     title="AgileFlow - Project Service",
#     description="Manages projects and project team members.",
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

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import engine
from app.routes import projects, members
from app.logging_config import setup_logging


# Configure logging for this microservice.
setup_logging("project-service")
logger = logging.getLogger(__name__)


# Create the FastAPI application.
app = FastAPI(
    title="AgileFlow - Project Service",
    description="Project management microservice for AgileFlow.",
    version="1.0.0"
)


# Handle unexpected exceptions across the application.
# This prevents internal error details from being exposed to clients.
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled exception: %s %s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Register Project and Project Member API routes.
app.include_router(projects.router)
app.include_router(members.router)


# Basic service information endpoint.
@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Welcome to AgileFlow Project Service",
        "service": settings.SERVICE_NAME
    }


# Check whether the service and its database are available.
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
        logger.exception("Project Service database health check failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
