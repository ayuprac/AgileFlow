import httpx

from fastapi import HTTPException

from app.config import settings



def _send_get_request(url: str, access_token: str):
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    try:
        response = httpx.get(
            url,
            headers=headers,
            timeout=5.0,
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="A dependent service is unavailable",
        )

    return response


def verify_project_access(project_id: str, access_token: str):
    url = f"{settings.PROJECT_SERVICE_URL}/projects/{project_id}"

    response = _send_get_request(url, access_token)

    if response.status_code == 401:
        raise HTTPException(
            status_code=401,
            detail="Authentication failed in Project Service",
        )

    if response.status_code == 403:
        raise HTTPException(
            status_code=403,
            detail="You don't have access to this project",
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Project not found",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Unexpected response from Project Service",
        )

    return response.json()


def verify_sprint_belongs_to_project(
    sprint_id: str,
    project_id: str,
    access_token: str,
):
    url = f"{settings.SPRINT_SERVICE_URL}/sprints/{sprint_id}"

    response = _send_get_request(url, access_token)

    if response.status_code == 401:
        raise HTTPException(
            status_code=401,
            detail="Authentication failed in Sprint Service",
        )

    if response.status_code == 403:
        raise HTTPException(
            status_code=403,
            detail="You don't have access to this sprint",
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Sprint not found",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Unexpected response from Sprint Service",
        )

    sprint_data = response.json()

    if sprint_data["project_id"] != project_id:
        raise HTTPException(
            status_code=400,
            detail="Sprint does not belong to this project",
        )

    return sprint_data

def verify_user_exists(user_id: str, access_token: str):
    url = f"{settings.AUTH_SERVICE_URL}/users/{user_id}"

    response = _send_get_request(url, access_token)

    if response.status_code == 401:
        raise HTTPException(
            status_code=401,
            detail="Authentication failed in Auth Service",
        )

    if response.status_code == 403:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to access this user",
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Unexpected response from Auth Service",
        )

    user_data = response.json()

    if user_data.get("is_active") is False:
        raise HTTPException(
            status_code=400,
            detail="Cannot assign a task to an inactive user",
        )

    return user_data