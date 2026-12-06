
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
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import engine
from app.routes import projects
#project and proj member  
from app.routes import projects, members

app = FastAPI(
    title="AgileFlow - Project Service",
    description="Project management microservice for AgileFlow.",
    version="1.0.0"
)

# Register Project routes
app.include_router(projects.router)
# Register Project Member routes
app.include_router(members.router)

@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Welcome to AgileFlow Project Service",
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