
# AgileFlow Database Design

AgileFlow uses four independent PostgreSQL databases.

## 1. Auth Database — auth_db

Owned by Auth Service.

Main table:
- users

Stores:
- User UUID
- Name
- Email
- Password hash
- Role
- Account status
- Created and updated timestamps

## 2. Project Database — project_db

Owned by Project Service.

Tables:
- projects
- project_members

Projects store project information and owner references.

Project members stores membership information and references project IDs and external user IDs.

## 3. Sprint Database — sprint_db

Owned by Sprint Service.

Main table:
- sprints

Stores:
- Sprint UUID
- Project UUID
- Name
- Goal
- Start date
- End date
- Status
- Created by
- Timestamps

## 4. Task Database — task_db

Owned by Task Service.

Main table:
- tasks

Stores:
- Task UUID
- Project UUID
- Sprint UUID
- Title
- Description
- Status
- Priority
- Assignee UUID
- Creator UUID
- Due date
- Timestamps

## 5. Database Design Principles

- Each service owns its database.
- Services do not directly query another service's database.
- External UUID references are validated through HTTP APIs where required.
- Alembic manages database schema migrations.
- PostgreSQL is used for persistent data storage.
