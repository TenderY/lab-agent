
from fastapi import APIRouter, Depends,UploadFile, File
from app.common.response import StandardResponse
from app.common.exceptions import CustomException
from app.config import ALLOWED_FILE_EXTENSIONS,MAX_UPLOAD_SIZE,UPLOAD_DIR
from app.schemas.file import FileResponse

import os
from pathlib import Path
import time
import uuid
import shutil

router = APIRouter(prefix="/file", tags=["文件管理"])

@router.post("/upload")
def upload(file: UploadFile = File(...)):
    # 文件上传接口
    if not file.filename:
        raise CustomException(message="文件名不能为空", code=400)
    original_name = os.path.basename(file.filename)

    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_FILE_EXTENSIONS:
        raise CustomException(message=f"不支持的文件后缀:{ext}")

    if file.size and file.size > MAX_UPLOAD_SIZE:
        raise CustomException(message=f"文件不能超过 {MAX_UPLOAD_SIZE // 1024 // 1024}MB")

    # 唯一磁盘存储名称
    disk_name = f"{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}{ext}"
    # 实际路径
    save_path = UPLOAD_DIR / disk_name

    # 流式写入
    with open(save_path,'wb') as f:
        shutil.copyfileobj(file.file,f)

    return StandardResponse.success(
        data=FileResponse(original_name=original_name,
                          disk_name=disk_name,
                          size=file.size,
                          url=f"/uploads/{disk_name}")
    )
