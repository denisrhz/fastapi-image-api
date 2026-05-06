"""Domain errors with stable codes for clients."""


class ImageError(Exception):
    """Base error — clients receive {error: code, detail: str}."""

    code: str = "image_error"
    status_code: int = 400

    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class UnsupportedFormatError(ImageError):
    code = "unsupported_format"
    status_code = 415


class InvalidImageError(ImageError):
    code = "invalid_image"
    status_code = 400


class InvalidParameterError(ImageError):
    code = "invalid_parameter"
    status_code = 422
