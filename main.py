from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router as api_router
from app.utils.logger import configure_logging


# Configure structured logging for the application. This ensures runtime errors
# are logged to stdout/stderr and are visible when running the service locally
# or in container platforms. Having a single logger also makes it easier to
# integrate with observability systems later (ELK, StackDriver, Datadog).
logger = configure_logging()


app = FastAPI(
    title="SHL Assessment Recommendation Agent",
    description=(
        "A conversational recommendation service that uses the SHL hosted catalog "
        "as the single source of truth."
    ),
)

app.include_router(api_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler that logs the error and returns a safe JSON response.

    This prevents the default HTML error response that clients like Postman show as
    "Internal Server Error" and instead returns a JSON payload. We intentionally
    avoid returning internal details to the client to prevent information leakage.
    """
    logger.exception("Unhandled exception during request", exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
