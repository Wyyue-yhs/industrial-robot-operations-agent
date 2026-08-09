def route_not_found() -> HttpResponse:
    return HttpResponse(
        404, error_body("ROUTE_NOT_FOUND", "route not found")
    )


def dispatch(method: str, path: str) -> HttpResponse:
    if method == "GET" and path == "/health/live":
        return HttpResponse(200, {"status": "ok"})
    return route_not_found()


def validate_error_response(response: HttpResponse) -> None:
    if response.status < 400:
        raise ValueError("response is not an error")
    error = response.body.get("error")
    if not isinstance(error, dict):
        raise AssertionError("missing error object")
    if set(error) < {"code", "message"}:
        raise AssertionError("error requires code and message")

    FASTAPI_APP_EXAMPLE = '''
    from fastapi import FastAPI

    app = FastAPI()

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "ok"}
    '''

FASTAPI_ROUTE_EXAMPLE = 1234
from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()

def get_adapter():
    return configured_adapter

@app.get("/tasks/{task_id}")
def get_task(task_id: str, adapter=Depends(get_adapter)):
    response = adapter.get(task_id)
    return JSONResponse(status_code=response.status, content=response.body)




FASTAPI_HANDLER_EXAMPLE = 123
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": {
            "code": "INVALID_INPUT",
            "message": "invalid input",
        }},
    )

@app.exception_handler(StarletteHTTPException)
async def framework_http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return JSONResponse(
            status_code=404,
            content={"error": {
                "code": "ROUTE_NOT_FOUND",
                "message": "route not found",
            }},
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {
            "code": "HTTP_ERROR",
            "message": "http request failed",
        }},
    )


