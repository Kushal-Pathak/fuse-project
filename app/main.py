from fastapi import FastAPI, Request

from app.router.router import router
from app.core.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="Fuse Project",
    version="1.0.0"
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request started: {request.method} {request.url.path}")

    response = await call_next(request)

    logger.info(
        f"Request completed: {request.method} {request.url.path} "
        f"Status: {response.status_code}"
    )

    return response


@app.get("/")
def root():
    return {
        "message": "Fuse Project API is running"
    }


app.include_router(router)