from fastapi import FastAPI
import uvicorn
from app.api.health import router as health_router

app = FastAPI(title="OrderFlow API")

app.include_router(health_router)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)