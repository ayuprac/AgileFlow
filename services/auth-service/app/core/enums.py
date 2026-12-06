
from enum import Enum


class UserRole(str, Enum):

    ADMIN = "admin"
    PRODUCT_OWNER = "product_owner"
    SCRUM_MASTER = "scrum_master"
    DEVELOPER = "developer"
