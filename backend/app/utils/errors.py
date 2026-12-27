"""Unified API error classes and Flask error handlers."""

from flask import Flask, jsonify, request


class APIError(Exception):
    """Structured error mapped to the unified JSON error envelope."""

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        code: str = "BAD_REQUEST",
        upstream_status: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.upstream_status = upstream_status


def error_response(
    message: str,
    status_code: int,
    code: str,
    upstream_status: int | None = None,
):
    payload = {
        "error": {
            "code": code,
            "message": message,
            "endpoint": request.path if request else None,
            "upstream_status": upstream_status,
        }
    }
    return jsonify(payload), status_code


def register_error_handlers(app: Flask) -> None:
    """Attach consistent JSON error handlers to the Flask app."""

    @app.errorhandler(APIError)
    def handle_api_error(exc: APIError):
        return error_response(
            message=exc.message,
            status_code=exc.status_code,
            code=exc.code,
            upstream_status=exc.upstream_status,
        )

    @app.errorhandler(404)
    def handle_not_found(_exc):
        return error_response(
            message="The requested resource was not found.",
            status_code=404,
            code="NOT_FOUND",
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(_exc):
        return error_response(
            message="HTTP method not allowed for this endpoint.",
            status_code=405,
            code="METHOD_NOT_ALLOWED",
        )

    @app.errorhandler(500)
    def handle_internal_error(_exc):
        return error_response(
            message="An unexpected server error occurred.",
            status_code=500,
            code="INTERNAL_ERROR",
        )
