from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logger import get_logger
from app.routers.customer_router import router as customer_router
from app.routers.employee_router import router as employee_router
from app.routers.office_router import router as office_router
from app.routers.order_router import router as order_router
from app.routers.orderdetail_router import router as orderdetail_router
from app.routers.payment_router import router as payment_router
from app.routers.product_router import router as product_router
from app.routers.products_router import router as products_router
from app.routers.productline_router import router as productline_router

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


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(
        f"Validation error for {request.method} {request.url.path}: {exc.errors()}"
    )
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors()
        },
    )


@app.get("/")
def root():
    return {
        "message": "Fuse Project API is running"
    }


app.include_router(customer_router)
app.include_router(products_router)
app.include_router(product_router)
app.include_router(productline_router)
app.include_router(office_router)
app.include_router(employee_router)
app.include_router(order_router)
app.include_router(orderdetail_router)
app.include_router(payment_router)
