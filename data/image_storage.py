import uuid
from pathlib import Path
import os
from fastapi import UploadFile, HTTPException
from dotenv import load_dotenv


load_dotenv()

# "supabase" para la entrega final, "local" para desarrollar sin Supabase
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND") or "supabase"

def _supabase():
    from supabase import create_client
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])


IMAGES_DIR = Path("/tmp/images")
#IMAGES_DIR = Path("images")
IMAGES_URL = "/images"
ALLOWED_TYPES = {
    "image/jpeg": "jpeg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/bmp": "bmp",
    "image/webp": "webp",
    "image/heic": "heic"
}
ALLOWED_FOLDERS = {
    "foods", "users"
}
MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def save_image(file: UploadFile, folder: str):
    '''
    Saves an image and returns its public URL. Raises HTTPException if it is not valid.
    '''
    if folder not in ALLOWED_FOLDERS:
        raise HTTPException(status_code=400, detail="Carpeta o modelo no permitido")
    extension = ALLOWED_TYPES.get(file.content_type)
    if not extension:
        raise HTTPException(status_code=415, detail="Formato no soportado. Usa JPG, PNG, WEBP, BMP o HEIC")
    content = file.file.read()
    if len(content) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="La imagen supera los 5 MB")

    file_name = f"{folder}_{uuid.uuid4().hex}.{extension}"
    if STORAGE_BACKEND == "supabase":
        missing = [v for v in ("SUPABASE_URL", "SUPABASE_SERVICE_KEY", "SUPABASE_BUCKET") if not os.getenv(v)]
        if missing:
            raise HTTPException(
                status_code=500,
                detail="Supabase no está configurado en el .env (falta " + ", ".join(missing) + "). "
                       "Para desarrollar pon STORAGE_BACKEND=local")
        bucket = os.environ["SUPABASE_BUCKET"]
        path = f"{folder}/{file_name}"
        print("BUCKET:", repr(bucket))
        print("PATH:", repr(path))
        print("SUPABASE URL CONFIGURADA:", bool(os.getenv("SUPABASE_URL")))
        try:
            client = _supabase()
            client.storage.from_(bucket).upload(path, content, {"content-type": file.content_type})
            return client.storage.from_(bucket).get_public_url(path)
        except Exception as error:
            raise HTTPException(status_code=502, detail=f"No se pudo subir la imagen a Supabase: {error}")

    folder_path = IMAGES_DIR / folder
    folder_path.mkdir(exist_ok=True)

    (folder_path / file_name).write_bytes(content)

    return f"{IMAGES_URL}/{folder}/{file_name}"