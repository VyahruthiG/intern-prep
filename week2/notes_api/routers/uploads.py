import logging
import os
import re
from uuid import uuid4

from fastapi import APIRouter, HTTPException, UploadFile

import config

logger = logging.getLogger("notes_api")

router = APIRouter(tags=["upload"])

CHUNK_SIZE = 1024 * 1024
MAX_BYTES = config.MAX_UPLOAD_MB * 1024 * 1024


def safe_name(filename):
    name = os.path.basename(filename.replace("\\", "/"))
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    return name.strip("._") or "file"


@router.post("/upload", status_code=201)
def upload_file(file: UploadFile):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file name provided")

    os.makedirs(config.UPLOAD_DIR, exist_ok=True)
    saved_as = f"{uuid4().hex}_{safe_name(file.filename)}"
    path = os.path.join(config.UPLOAD_DIR, saved_as)

    size = 0
    try:
        with open(path, "wb") as destination:
            while True:
                chunk = file.file.read(CHUNK_SIZE)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File is larger than {config.MAX_UPLOAD_MB} MB",
                    )
                destination.write(chunk)
    except HTTPException:
        os.remove(path)
        raise

    logger.info("Saved upload %s (%d bytes)", saved_as, size)
    return {
        "filename": file.filename,
        "saved_as": saved_as,
        "size": size,
        "content_type": file.content_type,
    }