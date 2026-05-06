from io import BytesIO

from PIL import Image


def _decode(content: bytes) -> Image.Image:
    return Image.open(BytesIO(content))


def test_resize_by_width_keeps_aspect(client, png_bytes):
    r = client.post(
        "/v1/resize",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"width": "100"},
    )
    assert r.status_code == 200
    out = _decode(r.content)
    assert out.size == (100, 50)  # source 200x100 → halved


def test_resize_by_height_keeps_aspect(client, png_bytes):
    r = client.post(
        "/v1/resize",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"height": "50"},
    )
    assert r.status_code == 200
    out = _decode(r.content)
    assert out.size == (100, 50)


def test_resize_force_dimensions(client, png_bytes):
    r = client.post(
        "/v1/resize",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"width": "300", "height": "300", "keep_aspect": "false"},
    )
    assert r.status_code == 200
    out = _decode(r.content)
    assert out.size == (300, 300)


def test_resize_requires_dimension(client, png_bytes):
    r = client.post(
        "/v1/resize",
        files={"file": ("in.png", png_bytes, "image/png")},
    )
    assert r.status_code == 422
    assert r.json()["error"] == "invalid_parameter"


def test_resize_rejects_negative_dimension(client, png_bytes):
    r = client.post(
        "/v1/resize",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"width": "-10"},
    )
    assert r.status_code == 422


def test_resize_rejects_invalid_image(client):
    r = client.post(
        "/v1/resize",
        files={"file": ("in.png", b"not-an-image", "image/png")},
        data={"width": "100"},
    )
    assert r.status_code == 400
    assert r.json()["error"] == "invalid_image"
