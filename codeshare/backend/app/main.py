from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import api_router
from app.socket import socket_app
from app.database.session import engine
from app.models.base import Base
# Import all models to ensure they are registered with Base
from app.models import *

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Automatically create database tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include REST API routers
app.include_router(api_router, prefix=settings.API_V1_STR)

# Mount Socket.IO application onto FastAPI
app.mount("/socket.io", socket_app)

@app.get("/")
async def root():
    return {"message": "Welcome to CodeShare API"}
