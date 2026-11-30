"""Authenticated uploads of craft photographs, including mobile HEIC images."""
from __future__ import annotations
import os
import secrets
import re
from io import BytesIO
from threading import Lock
from PIL import Image, ImageOps, UnidentifiedImageError
from pillow_heif import register_heif_opener
from pathlib import Path
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Response
from fastapi.responses import FileResponse
from .auth import current_user
from .db import Database, PostgresConnection, get_db

router=APIRouter(tags=['Media'])
MAX_SIZE = 5 * 1024 * 1024
MAX_UPLOAD_SIZE = 25 * 1024 * 1024
MAX_PIXELS = 50_000_000
IMAGE_FORMATS = {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp', 'HEIF': '.jpg'}
MEDIA_TYPES = {'.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp'}
# Render's free instance has limited RAM. Decode one full-resolution photo at a time.
DECODE_LOCK = Lock()
register_heif_opener(thumbnails=False, depth_images=False)


def media_dir()->Path:
    return Path(os.environ.get('INDIGENOUSCRAFT_MEDIA_DIR',str(Path(__file__).resolve().parent/'uploads')))

UPLOAD_FILENAME = re.compile(r'[0-9a-f]{32}\.(jpg|png|webp)')


def prepare_photo(data: bytes) -> tuple[bytes, str]:
    with DECODE_LOCK, Image.open(BytesIO(data), formats=list(IMAGE_FORMATS)) as decoded:
        pixels = decoded.width * decoded.height
        if pixels > MAX_PIXELS:
            raise HTTPException(422, 'Photo exceeds 50 megapixels. Choose a smaller copy.')
        if decoded.format in ('JPEG', 'PNG', 'WEBP') and len(data) <= MAX_SIZE and pixels <= 20_000_000:
            decoded.load()
            return data, IMAGE_FORMATS[decoded.format]

        decoded.draft('RGB', (2560, 2560))
        ImageOps.exif_transpose(decoded, in_place=True)
        decoded.thumbnail((2560, 2560), Image.Resampling.LANCZOS)
        with decoded.convert('RGB') as rgb:
            for quality in (88, 75, 60):
                with BytesIO() as output:
                    rgb.save(output, format='JPEG', quality=quality)
                    if output.tell() <= MAX_SIZE:
                        return output.getvalue(), '.jpg'
    raise HTTPException(422, 'Photo is too large after conversion. Choose a smaller copy.')


@router.post('/api/v1/images',status_code=201)
def upload_image(user: Annotated[dict, Depends(current_user)],
                 db: Annotated[Database, Depends(get_db)], file: UploadFile = File(...)):
    data = file.file.read(MAX_UPLOAD_SIZE + 1)
    if not data or len(data) > MAX_UPLOAD_SIZE:
        raise HTTPException(422, 'Choose a photo up to 25 MB.')
    try:
        data, ext = prepare_photo(data)
    except (UnidentifiedImageError, OSError, ValueError, RuntimeError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(422, 'Could not read this photo. Choose a JPG, PNG, WebP or HEIC/HEIF image.')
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
