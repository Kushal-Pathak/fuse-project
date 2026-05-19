from app.routers.customer_router import router as customer_router
from app.routers.employee_router import router as employee_router
from app.routers.office_router import router as office_router
from app.routers.order_router import router as order_router
from app.routers.orderdetail_router import router as orderdetail_router
from app.routers.payment_router import router as payment_router
from app.routers.product_router import router as product_router
from app.routers.productline_router import router as productline_router

__all__ = [
    "customer_router",
    "order_router",
    "product_router",
    "employee_router",
    "office_router",
    "payment_router",
    "orderdetail_router",
    "productline_router",
]
