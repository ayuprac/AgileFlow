import httpx
from fastapi import FastAPI, Request
from fastapi.responses import Response

import config

app = FastAPI(
    title="AgileFlow API Gateway",
    openapi_url=None             
)

from fastapi.openapi.docs import get_swagger_ui_html


# ---------- SERVICE ROUTING ----------

def get_service_url(path: str):
    if path.startswith("/auth") or path.startswith("/users"):
        return config.AUTH_SERVICE_URL

    if path.startswith("/sprints") or "/sprints" in path:
        return config.SPRINT_SERVICE_URL

    if path.startswith("/tasks") or "/tasks" in path:
        return config.TASK_SERVICE_URL

    if path.startswith("/projects"):
        return config.PROJECT_SERVICE_URL

    return None


# ---------- GATEWAY ROUTE ----------

@app.get("/")
def root():
    return {"message": "AgileFlow API Gateway is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/openapi.json", include_in_schema=False)
def unified_openapi():
    print("CUSTOM OPENAPI ENDPOINT CALLECD ")
    schema = build_unified_openapi()
    print("TOTAL PATHS:",len(schema["paths"]))
    return schema

# swagger all at once 
@app.get("/docs", include_in_schema=False)
def custom_docs():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="AgileFlow Unified API Docs"
    )


@app.api_route(
    "/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"]
)
async def gateway(request: Request, path: str):

    service_url = get_service_url(request.url.path)

    if service_url is None:
        return Response(
            content="Service route not found",
            status_code=404
        )

    target_url = f"{service_url}{request.url.path}"

    if request.url.query:
        target_url += f"?{request.url.query}"

    excluded_headers = {
        "host",
        "content-length",
        "connection",
        "transfer-encoding"
    }

    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() not in excluded_headers
    }

    body = await request.body()

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            backend_response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body
            )

        response_headers = {
            key: value
            for key, value in backend_response.headers.items()
            if key.lower() not in excluded_headers
        }

        return Response(
            content=backend_response.content,
            status_code=backend_response.status_code,
            headers=response_headers
        )

    except httpx.RequestError:
        return Response(
            content="Microservice is unavailable",
            status_code=502
        )


# ---------- UNIFIED OPENAPI ----------

SERVICE_LIST = [
    ("auth", config.AUTH_SERVICE_URL),
    ("project", config.PROJECT_SERVICE_URL),
    ("sprint", config.SPRINT_SERVICE_URL),
    ("task", config.TASK_SERVICE_URL),
]


def rename_refs(obj, prefix):
    """Rename component references to avoid schema collisions."""

    if isinstance(obj, dict):
        result = {}

        for key, value in obj.items():
            if key == "$ref" and isinstance(value, str):
                if value.startswith("#/components/"):
                    parts = value.split("/")
                    if len(parts) >= 4:
                       # parts[2] = prefix + "_" + parts[2]
                        parts[3] = prefix + "_" + parts[3]
                        value = "/".join(parts)

                result[key] = value
            else:
                result[key] = rename_refs(value, prefix)

        return result

    if isinstance(obj, list):
        return [rename_refs(item, prefix) for item in obj]

    return obj


def build_unified_openapi():

    unified = {
        "openapi": "3.1.0",
        "info": {
            "title": "AgileFlow Unified API",
            "description": (
                "Unified API documentation for AgileFlow "
                "microservices through the API Gateway."
            ),
            "version": "1.0.0"
        },
        "servers": [
            {"url":"/"}
        ],
        "paths": {},
        "components": {}
    }

    for service_name, service_url in SERVICE_LIST:

        try:
            response = httpx.get(
                f"{service_url}/openapi.json",
                timeout=10.0
            )
            response.raise_for_status()
            service_schema = response.json()

        except httpx.HTTPError:
            print(f"Could not fetch OpenAPI from {service_name}")
            continue

        # Merge endpoint definitions
        for path, methods in service_schema.get("paths", {}).items():

            # Avoid duplicate root/health routes
            if path in ["/", "/health"]:
                continue

            renamed_methods = rename_refs(methods, service_name)
            unified["paths"][path] = renamed_methods

        # Merge component definitions 
        for component_type, components in service_schema.get(
            "components", {}
        ).items():

            unified["components"].setdefault(component_type, {})

    # Security schemes must retain their original names
            if component_type == "securitySchemes":
                    unified["components"][component_type].update(components)
                    continue

    # Prefix other components to avoid naming conflicts
            renamed_components = rename_refs(components, service_name)

            for component_name, component_data in renamed_components.items():
                unified["components"][component_type][
                    f"{service_name}_{component_name}"
                ] = component_data

    return unified


