"""Authenticated upload of small JPG, PNG or WebP files for craft images."""
from __future__ import annotations
import os
import secrets
import re
from io import BytesIO
from PIL import Image, UnidentifiedImageError
from pathlib import Path
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Response
from fastapi.responses import FileResponse
from .auth import current_user
from .db import Database, PostgresConnection, get_db

router=APIRouter(tags=['Media'])
MAX_SIZE=5*1024*1024
MAGIC={
    'image/jpeg':(b'\xff\xd8\xff','.jpg'),
    'image/png':(b'\x89PNG\r\n\x1a\n','.png'),
    'image/webp':(b'RIFF','.webp'),
}

def media_dir()->Path:
    return Path(os.environ.get('INDIGENOUSCRAFT_MEDIA_DIR',str(Path(__file__).resolve().parent/'uploads')))

UPLOAD_FILENAME = re.compile(r'[0-9a-f]{32}\.(jpg|png|webp)')
MEDIA_TYPES = {ext: content_type for content_type, (_, ext) in MAGIC.items()}


@router.post('/api/v1/images',status_code=201)
def upload_image(user: Annotated[dict, Depends(current_user)],
                 db: Annotated[Database, Depends(get_db)], file: UploadFile = File(...)):
    if file.content_type not in MAGIC:
        raise HTTPException(422,'Only JPG, PNG and WebP images are supported')
    data=file.file.read(MAX_SIZE+1)
    if not data or len(data)>MAX_SIZE:
        raise HTTPException(422,'Image must be 1 byte to 5 MB')
    signature,ext=MAGIC[file.content_type]
    if not data.startswith(signature) or (ext=='.webp' and data[8:12]!=b'WEBP'):
        raise HTTPException(422,'Invalid image signature')
    # Magic bytes alone are insufficient: a forged header is not a valid image.
    try:
        with Image.open(BytesIO(data)) as decoded:
            expected = {'.jpg': 'JPEG', '.png': 'PNG', '.webp': 'WEBP'}[ext]
            if decoded.format != expected:
                raise HTTPException(422, 'Image format does not match declared type')
            if decoded.width * decoded.height > 20_000_000:
                raise HTTPException(422, 'Image dimensions exceed 20 megapixels')
            decoded.load()  # Fully decode to reject truncated or malformed files.
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(422, 'Invalid or corrupted image')
    filename = secrets.token_hex(16) + ext
    if isinstance(db, PostgresConnection):
        db.execute('INSERT INTO uploaded_images(filename,data) VALUES(?,?)', (filename, data))
        db.commit()
    else:
        folder = media_dir()
        folder.mkdir(parents=True, exist_ok=True)
        (folder / filename).write_bytes(data)
    return {'image_url': '/media/' + filename, 'size': len(data)}


@router.get('/media/{filename}')
def get_image(filename: str, db: Annotated[Database, Depends(get_db)]):
    if not UPLOAD_FILENAME.fullmatch(filename):
        raise HTTPException(404, 'Image not found')
    if isinstance(db, PostgresConnection):
        row = db.execute('SELECT data FROM uploaded_images WHERE filename=?', (filename,)).fetchone()
        if row:
            return Response(row['data'], media_type=MEDIA_TYPES[Path(filename).suffix])
    else:
        path = media_dir() / filename
        if path.is_file():
            return FileResponse(path)
    raise HTTPException(404, 'Image not found')
