
def error_body(code: str, message: str) -> dict[str, object]:
    return {"error": {"code": code, "message": message}}

class TaskNotFound(Exception):
    pass


class TaskConflict(Exception):
    pass


class RepositoryFailure(Exception):
    pass

class InvalidInput(Exception):
    pass

ERROR_MAP = {
    InvalidInput: (422, "INVALID_INPUT", "invalid input"),
    TaskNotFound: (404, "TASK_NOT_FOUND", "task not found"),
    TaskConflict: (409, "TASK_CONFLICT", "task conflict"),
    RepositoryFailure: (503, "SERVICE_UNAVAILABLE", "service unavailable"),
}


def map_exception(exc: Exception) -> HttpResponse:
    for exception_type, value in ERROR_MAP.items():
        if isinstance(exc, exception_type):
            status, code, default_message = value
            # 
            public_message = (
                str(exc).strip() or default_message
                if isinstance(exc, InvalidInput)
                else default_message
            )
            return HttpResponse(status, error_body(code, public_message))
    return HttpResponse(
        500, error_body("INTERNAL_ERROR", "internal server error")
    )