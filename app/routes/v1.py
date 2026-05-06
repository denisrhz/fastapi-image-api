"""V1 of the public API.

Versioned under `/v1` so the contract can evolve (`/v2`) without breaking existing
integrations. Multipart uploads only — keeps the API friendly for both `curl` and
SDKs without forcing base64 boilerplate.
"""

from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import Response

from app.errors import InvalidImageError
from app.processing import convert_format, resize, watermark

router = APIRouter()

_DEFAULT_MEDIA = "image/png"


@router.get("/")
def index() -> dict[str, list[str]]:
    """List of v1 operations."""
    return {
        "endpoints": [
            "POST /v1/resize",
            "POST /v1/watermark",
            "POST /v1/format",
        ],
    }


async def _read_upload(file: UploadFile) -> bytes:
    data = await file.read()
    if not data:
        raise InvalidImageError("Empty file upload")
    return data


@router.post("/resize", response_class=Response, responses={200: {"content": {"image/png": {}}}})
async def resize_endpoint(
    file: Annotated[UploadFile, File(description="Source image (png/jpeg/webp)")],
    width: Annotated[int | None, Form(description="Target width in pixels")] = None,
    height: Annotated[int | None, Form(description="Target height in pixels")] = None,
    keep_aspect: Annotated[bool, Form(description="Preserve aspect ratio")] = True,
) -> Response:
    data = await _read_upload(file)
    out = resize(data, width=width, height=height, keep_aspect=keep_aspect)
    return Response(content=out, media_type=_DEFAULT_MEDIA)


@router.post("/watermark", response_class=Response, responses={200: {"content": {"image/png": {}}}})
async def watermark_endpoint(
    file: Annotated[UploadFile, File(description="Source image")],
    text: Annotated[str, Form(description="Watermark text")],
    opacity: Annotated[int, Form(description="Alpha 0-255")] = 128,
) -> Response:
    data = await _read_upload(file)
    out = watermark(data, text=text, opacity=opacity)
    return Response(content=out, media_type=_DEFAULT_MEDIA)


@router.post("/format", response_class=Response)
async def format_endpoint(
    file: Annotated[UploadFile, File(description="Source image")],
    target: Annotated[str, Form(description="Target format: png, jpeg, or webp")],
    quality: Annotated[int, Form(description="Quality 1-100 (jpeg/webp only)")] = 90,
) -> Response:
    data = await _read_upload(file)
    out, _ext, mime = convert_format(data, target=target, quality=quality)
    return Response(content=out, media_type=mime)
