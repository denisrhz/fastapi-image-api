"""Pillow-backed image processing primitives.

Pure functions — no FastAPI imports. Easy to unit-test and swap for a
queue worker later if throughput grows.
"""

from io import BytesIO
from typing import Literal

from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

from app.errors import InvalidImageError, InvalidParameterError, UnsupportedFormatError

SupportedFormat = Literal["png", "jpeg", "webp"]
_PIL_FORMAT_MAP: dict[str, str] = {"png": "PNG", "jpeg": "JPEG", "jpg": "JPEG", "webp": "WEBP"}
_OUT_EXT: dict[str, str] = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp"}


def _open(data: bytes) -> Image.Image:
    try:
        img = Image.open(BytesIO(data))
        img.load()
        return img
    except UnidentifiedImageError as e:
        raise InvalidImageError("Cannot identify image data") from e


def _to_bytes(img: Image.Image, fmt: str, quality: int = 90) -> bytes:
    buf = BytesIO()
    save_kwargs: dict = {}
    if fmt == "JPEG":
        if img.mode in ("RGBA", "LA", "P"):
            img = img.convert("RGB")
        save_kwargs["quality"] = quality
        save_kwargs["optimize"] = True
    elif fmt == "WEBP":
        save_kwargs["quality"] = quality
    img.save(buf, format=fmt, **save_kwargs)
    return buf.getvalue()


def resize(data: bytes, width: int | None, height: int | None, keep_aspect: bool = True) -> bytes:
    if width is None and height is None:
        raise InvalidParameterError("At least one of `width` or `height` is required")
    if (width is not None and width <= 0) or (height is not None and height <= 0):
        raise InvalidParameterError("`width` and `height` must be positive integers")

    img = _open(data)
    src_w, src_h = img.size

    if keep_aspect:
        if width and not height:
            scale = width / src_w
            new_size = (width, max(1, round(src_h * scale)))
        elif height and not width:
            scale = height / src_h
            new_size = (max(1, round(src_w * scale)), height)
        else:
            scale = min(width / src_w, height / src_h)
            new_size = (max(1, round(src_w * scale)), max(1, round(src_h * scale)))
    else:
        new_size = (width or src_w, height or src_h)

    resized = img.resize(new_size, Image.Resampling.LANCZOS)
    pil_fmt = (img.format or "PNG").upper()
    if pil_fmt not in _OUT_EXT:
        pil_fmt = "PNG"
    return _to_bytes(resized, pil_fmt)


def watermark(data: bytes, text: str, opacity: int = 128) -> bytes:
    if not text:
        raise InvalidParameterError("`text` cannot be empty")
    if not 0 <= opacity <= 255:
        raise InvalidParameterError("`opacity` must be between 0 and 255")

    img = _open(data).convert("RGBA")
    overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)

    font_size = max(16, img.size[0] // 20)
    try:
        font = ImageFont.load_default(size=font_size)
    except TypeError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pos = (img.size[0] - tw - 16, img.size[1] - th - 16)
    draw.text(pos, text, fill=(255, 255, 255, opacity), font=font)

    out = Image.alpha_composite(img, overlay)
    pil_fmt = "PNG"
    return _to_bytes(out, pil_fmt)


def convert_format(data: bytes, target: str, quality: int = 90) -> tuple[bytes, str, str]:
    target_lower = target.lower()
    pil_fmt = _PIL_FORMAT_MAP.get(target_lower)
    if pil_fmt is None:
        raise UnsupportedFormatError(
            f"Format '{target}' not supported. Use one of: png, jpeg, webp"
        )
    if not 1 <= quality <= 100:
        raise InvalidParameterError("`quality` must be between 1 and 100")

    img = _open(data)
    out = _to_bytes(img, pil_fmt, quality=quality)
    return out, _OUT_EXT[pil_fmt], f"image/{pil_fmt.lower()}"
