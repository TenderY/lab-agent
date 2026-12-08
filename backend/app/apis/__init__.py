from fastapi import APIRouter
from app.apis.auth import router as auth_router
from app.apis.equ import router as equ_router
from app.apis.file import router as file_router
from app.apis.lab import router as lab_router
from app.apis.reservation import router as reservation_router
from app.apis.user import router as user_router
from app.apis.ai import router as ai_router

api = APIRouter(prefix="/api")

api.include_router(auth_router)
api.include_router(user_router)
api.include_router(lab_router)
api.include_router(equ_router)
api.include_router(reservation_router)
api.include_router(file_router)
api.include_router(ai_router)