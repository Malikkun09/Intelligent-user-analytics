from fastapi import HTTPException, status
from backend.app.core.security import get_current_user


# Role definitions
ROLES = {
    "admin": ["admin", "analyst", "user"],
    "analyst": ["analyst", "user"],
    "user": ["user"],
}


class RoleChecker:
    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles

    async def __call__(self, current_user: dict = Depends(get_current_user)):
        user_role = current_user.get("role", "user")
        if user_role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted for your role"
            )
        return current_user


# Pre-defined role checkers
require_admin = RoleChecker(["admin"])
require_analyst = RoleChecker(["admin", "analyst"])
require_any_user = RoleChecker(["admin", "analyst", "user"])
