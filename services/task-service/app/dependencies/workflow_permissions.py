from fastapi import HTTPException


MANAGER_ROLES = {
    "admin",
    "product_owner",
    "scrum_master",
}


def can_manage_workflow(user: dict) -> bool:
    return user["role"] in MANAGER_ROLES


def validate_status_permission(
    user: dict,
    task,
    new_status: str,
):
    role = user["role"]
    user_id = user["id"]

    # Managers can control the workflow for any task
    if can_manage_workflow(user):
        return

    # Developers can only modify their own assigned tasks
    if role == "developer":
        if task.assignee_id is None:
            raise HTTPException(
                status_code=403,
                detail="This task is not assigned to you",
            )

        if str(task.assignee_id) != str(user_id):
            raise HTTPException(
                status_code=403,
                detail="You can only update your own assigned tasks",
            )

        # Developers cannot mark tasks as DONE
        if new_status == "done":
            raise HTTPException(
                status_code=403,
                detail="Only a manager can mark a task as done",
            )

        return

    raise HTTPException(
        status_code=403,
        detail="You don't have permission to update task status",
    )