from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.products import router as products_router
from app.routes.inventory import router as inventory_router
from app.routes.clients import router as clients_router
from app.routes.sales import router as sales_router
from app.routes.invoices import router as invoices_router
from app.routes.reports import router as reports_router
from app.routes.config import router as config_router
from app.routes.subscriptions import router as subscriptions_router

__all__ = [
    "auth_router", "users_router", "products_router",
    "inventory_router", "clients_router", "sales_router",
    "invoices_router", "reports_router", "config_router",
    "subscriptions_router",
]
