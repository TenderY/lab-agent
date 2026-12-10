import asyncio
import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException,staticfiles
from fastapi.exceptions import RequestValidationError
from app.models.user import User
from app.models.lab import Lab
from app.models.reservation import Reservation
from app.models.equ import Equipment

from app.apis import api
from app.database import Base,engine,SessionLocal
from app.services.reservation_service import cancel_expired_pending_reservations
from app.config import UPLOAD_DIR

from app.services import kb_service
import traceback


from app.common.exceptions import(
    CustomException, 
    custom_exception_handler, 
    http_exception_handler, 
    validation_exception_handler, 
    global_exception_handler
)
from starlette.middleware.cors import CORSMiddleware


origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


Base.metadata.create_all(bind=engine)

logger = logging.getLogger(__name__)


def expire_pending_reservations() -> None:
    db = SessionLocal()
    try:
        cancel_expired_pending_reservations(db)
    finally:
        db.close()


async def run_reservation_expiration() -> None:
    while True:
        try:
            await asyncio.to_thread(expire_pending_reservations)
        except Exception:
            logger.exception("自动取消过期预约失败")
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    try:
        await asyncio.to_thread(kb_service.warmup)
    except Exception:
        traceback.print_exc()

    expiration_task = asyncio.create_task(run_reservation_expiration())
    try:
        yield
    finally:
        expiration_task.cancel()
        try:
            await expiration_task
        except asyncio.CancelledError:
            pass


app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api)

# 挂载静态文件目录 http://127.0.0.1:8000/uploads/xxx.jpg
app.mount("/uploads",staticfiles.StaticFiles(directory=UPLOAD_DIR),name="uploads")

app.add_exception_handler(CustomException, custom_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
# 全局异常处理器，必须放在最后，否则会覆盖其他异常处理器
app.add_exception_handler(Exception, global_exception_handler)


@app.get("/")
async def root():
    return {"message": "Hello, fastAPI!"}