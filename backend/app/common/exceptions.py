from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.common.response import StandardResponse

class CustomException(Exception):
    def __init__(self,  message: str, code: int = 400):
        self.code = code
        self.message = message
        super().__init__(message)


async def custom_exception_handler(request: Request, exc: CustomException):
    # 处理自定义异常
    return JSONResponse(
        status_code=exc.code,
        content=StandardResponse.error(message=exc.message, code=exc.code).model_dump()
    )

async def http_exception_handler(request: Request, exc: HTTPException):
    # 处理HTTP异常
    return JSONResponse(
        status_code=exc.status_code, 
        content=StandardResponse.error(message=exc.detail, code=exc.status_code).model_dump()
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # 处理验证异常
    return JSONResponse(
        status_code=422,
        content=StandardResponse.error(message="数据验证失败", code=422).model_dump()
    )

async def global_exception_handler(request: Request, exc: CustomException):
    # 处理全局异常
    return JSONResponse(
        status_code=500,
        content=StandardResponse.error(message="服务器内部错误", code=500).model_dump()
    )