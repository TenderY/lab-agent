from typing import Any

from pydantic import BaseModel, field_validator


class StandardResponse(BaseModel):
    # 封装标准响应格式
    code: int
    message: str
    data: Any = None

    @field_validator("data", mode="before")
    @classmethod
    def dump_nested_models(cls, value: Any) -> Any:
        # 允许直接传入 Pydantic 模型，自动转换为可序列化的 dict / list
        if isinstance(value, BaseModel):
            return value.model_dump()
        if isinstance(value, (list, tuple)):
            return [item.model_dump() if isinstance(item, BaseModel) else item for item in value]
        return value

    @classmethod
    def success(cls, message: str = "请求成功", data: Any = None):
        return cls(code=200, message=message, data=data)

    @classmethod
    def error(cls, message: str = "请求失败", code: int = 400):
        return cls(code=code, message=message)