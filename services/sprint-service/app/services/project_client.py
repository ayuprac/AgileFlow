import httpx

from fastapi import HTTPException

from app.config import settings


def verify_project_access(project_id: str, access_token: str):
    url = f"{settings.PROJECT_SERVICE_URL}/projects/{project_id}"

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
            detail="Project Service is unavailable",
        )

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