
from fastapi import APIRouter, Depends, UploadFile, File
from app.dependencies.auth import get_current_user
from app.common.response import StandardResponse
from app.common.exceptions import CustomException
from app.config import ALLOWED_FILE_EXTENSIONS,MAX_UPLOAD_SIZE,UPLOAD_DIR
from app.schemas.file import FileResponse

import os
from pathlib import Path
import time
import uuid

router = APIRouter(prefix="/file", tags=["文件管理"])

IMAGE_SIGNATURES = {
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".gif": (b"GIF87a", b"GIF89a"),
    ".bmp": (b"BM",),
}


@router.post("/upload", dependencies=[Depends(get_current_user)])
def upload(file: UploadFile = File(...)):
    # 文件上传接口
    if not file.filename:
        raise CustomException(message="文件名不能为空", code=400)
    original_name = os.path.basename(file.filename)

    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_FILE_EXTENSIONS:
        raise CustomException(message=f"不支持的文件后缀:{ext}")

    if file.size is not None and file.size > MAX_UPLOAD_SIZE:
        raise CustomException(message=f"文件不能超过 {MAX_UPLOAD_SIZE // 1024 // 1024}MB")

    # 唯一磁盘存储名称
    disk_name = f"{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}{ext}"
    # 实际路径
    save_path = UPLOAD_DIR / disk_name

    # 流式写入
    bytes_written = 0
    upload_complete = False
    try:
        with open(save_path, "wb") as target:
            first_chunk = file.file.read(1024 * 1024)
            if not any(
                first_chunk.startswith(signature)
                for signature in IMAGE_SIGNATURES[ext]
            ):
                raise CustomException(message="文件内容与图片格式不匹配")
            bytes_written = len(first_chunk)
            if bytes_written > MAX_UPLOAD_SIZE:
                raise CustomException(
                    message=f"文件不能超过 {MAX_UPLOAD_SIZE // 1024 // 1024}MB"
                )
            target.write(first_chunk)
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                bytes_written += len(chunk)
                if bytes_written > MAX_UPLOAD_SIZE:
                    raise CustomException(
                        message=f"文件不能超过 {MAX_UPLOAD_SIZE // 1024 // 1024}MB"
                    )
                target.write(chunk)
        upload_complete = True
    finally:
        if not upload_complete:
            save_path.unlink(missing_ok=True)

    return StandardResponse.success(
        data=FileResponse(original_name=original_name,
                          disk_name=disk_name,
                          size=bytes_written,
                          url=f"/uploads/{disk_name}")
    )
