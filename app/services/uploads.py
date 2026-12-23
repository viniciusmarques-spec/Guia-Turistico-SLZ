import os
import re
import unicodedata
import uuid
from functools import wraps
from pathlib import Path

from flask import current_app, abort, flash, redirect, url_for
from flask_login import current_user
from PIL import Image


def slugify(text: str) -> str:
    """Converte texto em slug amigável para URL."""
    normalized = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", normalized).strip().lower()
    return re.sub(r"[-\s]+", "-", cleaned) or "item"


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Faça login como administrador para acessar o painel.", "warning")
            return redirect(url_for("auth.login"))
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def partner_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Faça login para acessar o painel do parceiro.", "warning")
            return redirect(url_for("auth.login"))
        if not (current_user.is_partner or current_user.is_admin):
            flash("Cadastre seu estabelecimento e aguarde aprovação para acessar esta área.", "info")
            return redirect(url_for("partners.apply"))
        return view(*args, **kwargs)
    return wrapped


def allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config.get("ALLOWED_EXTENSIONS", {"png", "jpg", "jpeg", "webp"})


def save_uploaded_image(file_storage, max_size=(1400, 900)) -> str | None:
    """Salva e redimensiona imagem com Pillow. Retorna o nome do arquivo ou None."""
    if not file_storage or not getattr(file_storage, "filename", ""):
        return None
    if not allowed_file(file_storage.filename):
        raise ValueError("Formato de imagem não suportado. Use PNG, JPG, JPEG, WEBP ou GIF.")

    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    dest = upload_dir / filename

    if ext == "svg":
        file_storage.save(dest)
        return filename

    try:
        image = Image.open(file_storage.stream)
        image = image.convert("RGB") if ext in {"jpg", "jpeg"} and image.mode != "RGB" else image
        image.thumbnail(max_size)
        save_kwargs = {"quality": 85, "optimize": True} if ext in {"jpg", "jpeg", "webp"} else {}
        image.save(dest, **save_kwargs)
    except Exception:
        # Fallback seguro caso o stream já tenha sido lido ou imagem não precise de reencode
        file_storage.stream.seek(0)
        file_storage.save(dest)

    return filename


def delete_uploaded_image(filename: str | None) -> None:
    """Remove arquivo enviado pelo usuário, ignorando imagens estáticas padrão."""
    if not filename or filename.startswith(("http://", "https://", "/")):
        return
    path = Path(current_app.config["UPLOAD_FOLDER"]) / filename
    if path.exists() and path.is_file():
        try:
            os.remove(path)
        except OSError:
            pass
