
# AgileFlow API Documentation

Base URL: http://localhost:8000

All protected endpoints require:

Authorization: Bearer <access_token>

## 1. Auth Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /auth/register | Register user |
| POST | /auth/login | Login |
| GET | /users/me | Get current user |
| GET | /users/{user_id} | Get user |
| PUT | /users/{user_id} | Update user |
| PATCH | /users/{user_id}/role | Update user role |

## 2. Project Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /projects/ | Create project |
| GET | /projects/ | List projects |
| GET | /projects/{project_id} | Get project |
| PUT | /projects/{project_id} | Update project |
| DELETE | /projects/{project_id} | Delete project |
| GET | /projects/{project_id}/members | List members |
| POST | /projects/{project_id}/members | Add member |
| DELETE | /projects/{project_id}/members/{user_id} | Remove member |

## 3. Sprint Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /projects/{project_id}/sprints | Create sprint |
| GET | /projects/{project_id}/sprints | List project sprints |
| GET | /sprints/{sprint_id} | Get sprint |
| PUT | /sprints/{sprint_id} | Update sprint |
| DELETE | /sprints/{sprint_id} | Delete sprint |
| POST | /sprints/{sprint_id}/start | Start sprint |
| POST | /sprints/{sprint_id}/complete | Complete sprint |
| POST | /sprints/{sprint_id}/cancel | Cancel sprint |

## 4. Task Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /projects/{project_id}/tasks | Create task |
| GET | /projects/{project_id}/tasks | List tasks |
| GET | /tasks/{task_id} | Get task |
| PUT | /tasks/{task_id} | Update task |
| DELETE | /tasks/{task_id} | Delete task |
| PATCH | /tasks/{task_id}/assign | Assign task |
| PATCH | /tasks/{task_id}/unassign | Unassign task |
| PATCH | /tasks/{task_id}/status | Update task status |

## 5. Task Status Workflow

- todo → in_progress
- in_progress → in_review
- in_review → in_progress
- in_review → done

Developers can update their assigned tasks but cannot mark them Done.

Manager roles can manage task workflow.

## 6. Error Responses

| Status | Meaning |
|---|---|
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 409 | Conflict |
| 422 | Validation Error |
| 500 | Internal Server Error |
| 502 | Downstream service unavailable |
