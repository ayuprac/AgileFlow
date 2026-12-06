# AgileFlow — Microservices-Based Agile Project Management Platform

AgileFlow is a backend-based Agile project management platform built using FastAPI microservices. It helps teams manage projects, sprints, tasks, assignments, and task workflows using role-based access control.

## Features

- JWT-based authentication and authorization
- Four independent microservices
- Separate PostgreSQL database for each service
- Project and project-member management
- Sprint creation and lifecycle management
- Task creation, assignment, and workflow management
- Role-based permissions
- Inter-service communication using HTTPX
- Centralized API Gateway
- Unified Swagger API documentation
- Database migrations using Alembic

## Architecture

AgileFlow consists of five FastAPI applications:

| Application | Port | Responsibility |
|---|---:|---|
| API Gateway | 8000 | Central entry point and request routing |
| Auth Service | 8001 | Authentication, users, JWT |
| Project Service | 8002 | Projects and project members |
| Sprint Service | 8003 | Sprint management |
| Task Service | 8004 | Task management and workflow |

Each microservice owns its own PostgreSQL database.

## Technology Stack

- **Backend:** Python, FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Migrations:** Alembic
- **Authentication:** JWT, PyJWT, Argon2
- **Inter-service communication:** HTTPX
- **API documentation:** Swagger UI / OpenAPI
- **Testing:** Pytest
- **Version control:** Git and GitHub

## User Roles

- Admin
- Product Owner
- Scrum Master
- Developer

## API Documentation

Unified Swagger UI:

`http://localhost:8000/docs`

Individual service documentation:

- Auth: `http://localhost:8001/docs`
- Project: `http://localhost:8002/docs`
- Sprint: `http://localhost:8003/docs`
- Task: `http://localhost:8004/docs`

## Project Structure

```text
scrum-management-system/
│
├── api-gateway/
│
├── services/
│   ├── auth-service/
│   ├── project-service/
│   ├── sprint-service/
│   └── task-service/
│
├── docs/
│
├── .gitignore
├── .env.example
└── README.md
```

## Databases

| Service | Database |
|---|---|
| Auth Service | auth_db |
| Project Service | project_db |
| Sprint Service | sprint_db |
| Task Service | task_db |

Each service manages its own database and communicates with other services through HTTP APIs.

## Running the Project Locally

### 1. Prerequisites

- Python 3.12
- PostgreSQL
- Git
- VS Code (recommended)

### 2. Configure environment variables

Create the required `.env` files using the corresponding `.env.example` files.

Configure database URLs, JWT settings, and service URLs.

Never commit actual secrets or database passwords.

### 3. Start the microservices

Open separate terminals for each service.

Start Auth Service:

```powershell
cd services/auth-service
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8001
```

Start Project Service:

```powershell
cd services/project-service
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8002
```

Start Sprint Service:

```powershell
cd services/sprint-service
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8003
```

Start Task Service:

```powershell
cd services/task-service
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8004
```

### 4. Start API Gateway

Open another terminal:

```powershell
cd api-gateway
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload --port 8000
```

### 5. Open Swagger

Visit:

`http://localhost:8000/docs`

Login through Auth Service and use the returned JWT access token to authorize protected endpoints.

## Testing

Run the tests from each microservice directory using:

```powershell
pytest
```

For manual API testing, use the unified Swagger documentation through the API Gateway.

## Security

- Passwords are hashed using Argon2.
- JWT tokens are used for authentication.
- Role-based authorization controls access to operations.
- Services validate JWTs independently.
- Database credentials and JWT secrets are configured through environment variables.

## Future Enhancements

- Dockerize all microservices
- Docker Compose orchestration
- Container networking and persistent volumes
- CI/CD using GitHub Actions
- Cloud deployment

## Author

Developed as a microservices-based Agile project management platform.