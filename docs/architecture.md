
# AgileFlow Architecture

## 1. Overview

AgileFlow follows a microservices architecture consisting of four independent business services and one API Gateway.

## 2. Components

- API Gateway: Routes client requests to the appropriate service.
- Auth Service: Handles users, login, registration, and JWT generation.
- Project Service: Manages projects and project members.
- Sprint Service: Manages sprints and sprint lifecycle.
- Task Service: Manages tasks, assignments, and workflow.

## 3. Communication

- Client communicates with the API Gateway.
- Gateway forwards requests to the relevant microservice.
- Task Service communicates with Project, Sprint, and Auth Services.
- Sprint Service communicates with Project Service.
- Each service accesses only its own database.

## 4. Ports

| Component | Port |
|---|---:|
| Gateway | 8000 |
| Auth | 8001 |
| Project | 8002 |
| Sprint | 8003 |
| Task | 8004 |

## 5. Database ownership

- Auth Service → auth_db
- Project Service → project_db
- Sprint Service → sprint_db
- Task Service → task_db

## 6. Authentication flow

1. User submits credentials to Auth Service.
2. Auth Service validates credentials.
3. Auth Service issues a JWT access token.
4. Client sends the token in the Authorization header.
5. Gateway forwards the request and token.
6. The receiving service validates the JWT and checks permissions.
