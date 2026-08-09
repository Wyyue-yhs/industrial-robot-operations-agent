def internal_error(correlation_id: str) -> HttpResponse:
    return HttpResponse(
        500,
        {
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "internal server error",
                "correlation_id": correlation_id,
            }
        },
    )


from typing import Protocol


class ErrorLogger(Protocol):
    def exception(
        self, message: str, *, correlation_id: str, error: Exception
    ) -> None: ...

def redact_unknown(
    action: object, logger: ErrorLogger, correlation_id: str
) -> HttpResponse:
    try:
        return action()
    except Exception as exc:
        logger.exception(
            "unhandled HTTP adapter error",
            correlation_id=correlation_id,
            error=exc,
        )
        return internal_error(correlation_id)