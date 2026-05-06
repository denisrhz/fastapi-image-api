from io import BytesIO

from PIL import Image


def test_watermark_returns_png(client, png_bytes):
    r = client.post(
        "/v1/watermark",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"text": "© denisrhz"},
    )
    assert r.status_code == 200
    out = Image.open(BytesIO(r.content))
    assert out.format == "PNG"
    assert out.size == (200, 100)


def test_watermark_rejects_empty_text(client, png_bytes):
    r = client.post(
        "/v1/watermark",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"text": ""},
    )
    assert r.status_code == 422


def test_watermark_rejects_bad_opacity(client, png_bytes):
    r = client.post(
        "/v1/watermark",
        files={"file": ("in.png", png_bytes, "image/png")},
        data={"text": "x", "opacity": "999"},
    )
    assert r.status_code == 422
