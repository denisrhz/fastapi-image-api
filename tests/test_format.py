from io import BytesIO

from PIL import Image


def test_convert_to_jpeg(client, png_bytes):
    r = client.post(
        "/v1/format",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"target": "jpeg"},
    )
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/jpeg"
    out = Image.open(BytesIO(r.content))
    assert out.format == "JPEG"


def test_convert_to_webp(client, png_bytes):
    r = client.post(
        "/v1/format",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"target": "webp"},
    )
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/webp"


def test_convert_rejects_unknown_format(client, png_bytes):
    r = client.post(
        "/v1/format",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"target": "bmp"},
    )
    assert r.status_code == 415
    assert r.json()["error"] == "unsupported_format"


def test_convert_rejects_bad_quality(client, png_bytes):
    r = client.post(
        "/v1/format",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"target": "jpeg", "quality": "200"},
    )
    assert r.status_code == 422
