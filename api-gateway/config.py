#this is for local env
# AUTH_SERVICE_URL = "http://127.0.0.1:8001"
# PROJECT_SERVICE_URL = "http://127.0.0.1:8002"
# SPRINT_SERVICE_URL = "http://127.0.0.1:8003"
# TASK_SERVICE_URL = "http://127.0.0.1:8004"


import os

AUTH_SERVICE_URL = os.getenv(
    "AUTH_SERVICE_URL", "http://127.0.0.1:8001"
)

PROJECT_SERVICE_URL = os.getenv(
    "PROJECT_SERVICE_URL", "http://127.0.0.1:8002"
)

SPRINT_SERVICE_URL = os.getenv(
    "SPRINT_SERVICE_URL", "http://127.0.0.1:8003"
)

TASK_SERVICE_URL = os.getenv(
    "TASK_SERVICE_URL", "http://127.0.0.1:8004"
)
