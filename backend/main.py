"""
Frostrek AI Calling Agent — FastAPI Application
Main entry point for the backend server.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models.database import create_tables
from routes import vapi_webhook, outbound, dashboard, callbacks


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    create_tables()
    print("✅ Database tables created")
    print("🤖 Nova is ready to take calls!")
    yield


app = FastAPI(
    title="Frostrek AI Calling Agent",
    description="Nova — AI front desk sales representative for Frostrek LLP",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(vapi_webhook.router, tags=["Vapi Webhook"])
app.include_router(outbound.router, tags=["Outbound Calls"])
app.include_router(dashboard.router, tags=["Dashboard"])
app.include_router(callbacks.router, tags=["Callbacks"])


@app.get("/")
def root():
    return {
        "name": "Frostrek AI Calling Agent",
        "agent": "Nova",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
