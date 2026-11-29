from fastapi import FastAPI
import uvicorn

from app.api.auth import auth_router, users_router
from app.api.health import router as health_router
from app.api.orders import router as order_router
from app.api.couriers import router as courier_router
from app.core.exception_handlers import register_exception_handlers

app = FastAPI(title="OrderFlow API")

register_exception_handlers(app)
app.include_router(health_router)
app.include_router(courier_router)
app.include_router(order_router)
app.include_router(auth_router)
app.include_router(users_router)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)