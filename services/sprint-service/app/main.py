
# from fastapi import FastAPI, HTTPException
# from sqlalchemy import text
# from sqlalchemy.exc import SQLAlchemyError

# from app.config import settings
# from app.database import engine


# app = FastAPI(
#     title="AgileFlow - Sprint Service",
#     description="Manages sprints and sprint-related activities.",
#     version="1.0.0"
# )


# @app.get("/", tags=["Health"])
# def root():

#     return {
#         "message": "Welcome to AgileFlow Sprint Service",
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
from app.routes.sprints import router as sprint_router


app = FastAPI(
    title="AgileFlow - Sprint Service",
    description="Sprint planning and lifecycle management microservice.",
    version="1.0.0"
)

# Register Sprint APIs
app.include_router(sprint_router)

@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Welcome to AgileFlow Sprint Service",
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