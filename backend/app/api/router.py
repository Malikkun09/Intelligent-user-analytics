from fastapi import APIRouter
from backend.app.api.routes import auth, users, activities, ml
from backend.app.core.config import settings


api_router = APIRouter(prefix=settings.API_V1_PREFIX)

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(activities.router)
api_router.include_router(ml.router)
