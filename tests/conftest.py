"""Shared test fixtures."""

from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def _make_png(width: int = 200, height: int = 100, color: tuple[int, int, int] = (200, 80, 40)) -> bytes:
    img = Image.new("RGB", (width, height), color)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def png_bytes() -> bytes:
    return _make_png()


@pytest.fixture
def png_factory():
    return _make_png
