# fastapi-image-api

Public REST API for image processing — resize, watermark, format conversion.
Built on **FastAPI + Pillow**, packaged with `uv`, dockerised, tested with `pytest`.

Designed as a small but realistic example of how to ship a public API: versioning,
typed contracts, OpenAPI docs, healthchecks, and clear error semantics.

## Endpoints

| Method | Path             | Description                                     |
|--------|------------------|-------------------------------------------------|
| GET    | `/health`        | Liveness probe (orchestrators, K8s, Docker)     |
| GET    | `/`              | Service metadata + entry points                 |
| GET    | `/v1/`           | List of v1 operations                           |
| POST   | `/v1/resize`     | Resize an image (width/height, optional aspect) |
| POST   | `/v1/watermark`  | Burn a text watermark                           |
| POST   | `/v1/format`     | Convert between PNG, JPEG, WEBP                 |
| GET    | `/docs`          | Swagger UI                                      |
| GET    | `/openapi.json`  | OpenAPI 3 schema                                |

All `/v1/*` endpoints accept `multipart/form-data` with a `file` field.

## Quick start

```bash
# Local dev (requires uv)
uv sync --extra dev
uv run uvicorn app.main:app --reload

# Tests
uv run pytest

# Docker
docker compose up --build
curl -fsS http://localhost:8000/health
```

## Examples

```bash
# Resize to width 300, keep aspect
curl -X POST http://localhost:8000/v1/resize \
    -F "file=@photo.jpg" \
    -F "width=300" \
    --output resized.png

# Watermark
curl -X POST http://localhost:8000/v1/watermark \
    -F "file=@photo.jpg" \
    -F "text=© denisrhz" \
    --output watermarked.png

# Convert PNG to WebP
curl -X POST http://localhost:8000/v1/format \
    -F "file=@photo.png" \
    -F "target=webp" \
    -F "quality=85" \
    --output photo.webp
```

## Design notes

**Versioning.** The public surface lives under `/v1` so future breaking changes
(e.g., default resize behaviour) ship as `/v2` without forcing existing clients
to change. Meta endpoints (`/health`, `/`, `/docs`) live outside the version
prefix because they describe the service, not the contract.

**Multipart over base64.** Image data is uploaded as `multipart/form-data`. This
keeps `curl` examples one-liners and avoids 33% bloat from base64.

**Stable error codes.** Errors return `{ "error": "<code>", "detail": "<message>" }`
with a stable string code (`invalid_image`, `invalid_parameter`,
`unsupported_format`). Clients can switch on `error` without parsing prose.

**Pillow as the engine, not the API.** `app/processing.py` contains pure
functions over `bytes` — no FastAPI imports. That makes the processing layer
trivial to unit-test today and easy to move behind a queue worker later if
throughput grows.

**Healthcheck first.** `GET /health` is the contract orchestrators rely on
(Docker, ECS, K8s). It is intentionally lightweight: no DB, no upstream calls,
returns `{status, version}`.

**Format quirks handled.** JPEG cannot store an alpha channel; the converter
flattens RGBA → RGB before save. WebP and PNG keep alpha. Quality only applies
to lossy formats.

## Project layout

```
fastapi-image-api/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI app, CORS, error handler, health
│   ├── errors.py          # ImageError + typed subclasses
│   ├── processing.py      # Pillow primitives (pure functions)
│   └── routes/
│       └── v1.py          # /v1/resize, /v1/watermark, /v1/format
├── tests/
│   ├── conftest.py        # TestClient + PNG fixture factory
│   ├── test_meta.py
│   ├── test_resize.py
│   ├── test_watermark.py
│   └── test_format.py
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## Tech

- **Python** 3.11+
- **FastAPI** 0.115+
- **Pillow** 11+
- **uvicorn** with the `[standard]` extras (httptools, uvloop, websockets)
- **pytest** + FastAPI's `TestClient`
- **uv** for dependency management

## License

MIT — see header in `pyproject.toml`.

---

Built by [Denis Ryzhkov](https://github.com/denisrhz) — full-stack developer
based in Bratislava 🇸🇰. Available for B2B contract roles in the EU
(Python / FastAPI / Vue / AI integration).
