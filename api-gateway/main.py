
import logging

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.openapi.docs import get_swagger_ui_html

import config
from logging_config import setup_logging


# Configure logging for the API Gateway.
setup_logging("api-gateway")
logger = logging.getLogger(__name__)


# Create the FastAPI application.
# Automatic OpenAPI generation is disabled because
# we combine the OpenAPI schemas from all microservices.
app = FastAPI(
    title="AgileFlow API Gateway",
    openapi_url=None
)


# Handle unexpected exceptions within the Gateway.
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled gateway exception: %s %s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# --------------------------------------------------
# SERVICE ROUTING
# --------------------------------------------------

def get_service_url(path: str):
    """
    Identify the destination microservice based on the API path.
    """

    if path.startswith("/auth") or path.startswith("/users"):
        return config.AUTH_SERVICE_URL

    if path.startswith("/sprints"):
        return config.SPRINT_SERVICE_URL

    if path.startswith("/tasks"):
        return config.TASK_SERVICE_URL

    if path.startswith("/projects"):
        return config.PROJECT_SERVICE_URL

    return None


# --------------------------------------------------
# GATEWAY BASIC ENDPOINTS
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "AgileFlow API Gateway is running"
    }


@app.get("/health")
def health():
    # This checks the Gateway process itself.
    # It does not check the availability of downstream services.
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# UNIFIED SWAGGER DOCUMENTATION
# --------------------------------------------------

@app.get("/openapi.json", include_in_schema=False)
def unified_openapi():
    logger.info("Unified OpenAPI endpoint called")

    schema = build_unified_openapi()

    logger.info("Unified OpenAPI contains %d paths", len(schema["paths"]))

    return schema


@app.get("/docs", include_in_schema=False)
def custom_docs():
    # Display the combined Swagger UI for all microservices.
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="AgileFlow Unified API Docs"
    )


# --------------------------------------------------
# REQUEST PROXYING
# --------------------------------------------------

@app.api_route(
    "/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"]
)
async def gateway(request: Request, path: str):
    """
    Forward incoming client requests to the appropriate microservice.
    Return the microservice's response to the client.
    """

    # Determine which microservice handles this path.
    service_url = get_service_url(request.url.path)

    if service_url is None:
        logger.warning("No service found for path: %s", request.url.path)

        return Response(
            content="Service route not found",
            status_code=404
        )

    # Construct the destination URL, preserving the original path.
    target_url = f"{service_url}{request.url.path}"

    # Preserve query parameters, if present.
    if request.url.query:
        target_url += f"?{request.url.query}"

    # Exclude hop-by-hop and host-specific headers.
    excluded_headers = {
        "host",
        "content-length",
        "connection",
        "transfer-encoding"
    }

    # Forward the remaining request headers, including Authorization.
    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() not in excluded_headers
    }

    # Read the incoming request body.
    body = await request.body()

    try:
        # Send the request to the destination microservice.
        async with httpx.AsyncClient(timeout=30.0) as client:
            backend_response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body
            )

        # Exclude headers that should not be forwarded directly.
        response_headers = {
            key: value
            for key, value in backend_response.headers.items()
            if key.lower() not in excluded_headers
        }

        # Return the backend response without changing its status code.
        return Response(
            content=backend_response.content,
            status_code=backend_response.status_code,
            headers=response_headers
        )

    except httpx.RequestError:
        # A RequestError means the Gateway could not communicate
        # successfully with the destination microservice.
        logger.exception(
            "Could not reach microservice at %s",
            target_url
        )

        return Response(
            content="Microservice is unavailable",
            status_code=502
        )


# --------------------------------------------------
# UNIFIED OPENAPI SCHEMA
# --------------------------------------------------

# Each entry maps a service name to its internal Docker URL.
SERVICE_LIST = [
    ("auth", config.AUTH_SERVICE_URL),
    ("project", config.PROJECT_SERVICE_URL),
    ("sprint", config.SPRINT_SERVICE_URL),
    ("task", config.TASK_SERVICE_URL),
]


def rename_refs(obj, prefix):
    """
    Prefix component references with the service name.

    This avoids naming conflicts when schemas from multiple
    microservices are combined into one OpenAPI document.
    """

    if isinstance(obj, dict):
        result = {}

        for key, value in obj.items():

            if key == "$ref" and isinstance(value, str):

                # Rename references pointing to OpenAPI components.
                if value.startswith("#/components/"):
                    parts = value.split("/")

                    if len(parts) >= 4:
                        parts[3] = prefix + "_" + parts[3]
                        value = "/".join(parts)

                result[key] = value

            else:
                result[key] = rename_refs(value, prefix)

        return result

    if isinstance(obj, list):
        return [
            rename_refs(item, prefix)
            for item in obj
        ]

    return obj


def build_unified_openapi():
    """
    Fetch the OpenAPI schema from every microservice
    and combine their paths and components.
    """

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
            {"url": "/"}
        ],
        "paths": {},
        "components": {}
    }

    # Fetch and merge each microservice's OpenAPI schema.
    for service_name, service_url in SERVICE_LIST:

        try:
            response = httpx.get(
                f"{service_url}/openapi.json",
                timeout=10.0
            )

            response.raise_for_status()
            service_schema = response.json()

        except httpx.HTTPError:
            logger.exception(
                "Could not fetch OpenAPI schema from %s",
                service_name
            )
            continue

        # Merge API paths, excluding individual root and health endpoints.
        for path, methods in service_schema.get("paths", {}).items():

            if path in ["/", "/health"]:
                continue

            renamed_methods = rename_refs(methods, service_name)
            unified["paths"][path] = renamed_methods

        # Merge component schemas and other reusable OpenAPI components.
        for component_type, components in service_schema.get(
            "components", {}
        ).items():

            unified["components"].setdefault(component_type, {})

            # Keep security scheme names unchanged so that
            # security references remain compatible across services.
            if component_type == "securitySchemes":
                unified["components"][component_type].update(components)
                continue

            # Prefix other component names to avoid collisions.
            renamed_components = rename_refs(
                components,
                service_name
            )

            for component_name, component_data in renamed_components.items():
                unified["components"][component_type][
                    f"{service_name}_{component_name}"
                ] = component_data

    return unified