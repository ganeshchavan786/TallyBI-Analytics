"""
FastAPI Application Entry Point
Main application with middleware, routers, and lifecycle events
"""
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.config import settings
from app.core.logging import setup_logging, logger
from app.core.middleware import RequestLoggingMiddleware, PerformanceMiddleware
from app.api.v1.router import api_router
from app.db.init_db import init_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events
    Handles startup and shutdown logic
    """
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # Initialize database
    init_database()
    logger.info("Database initialized")
    
    # Additional startup tasks can go here
    # e.g., start background tasks, connect to external services
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")
    # Cleanup tasks here


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Advanced FastAPI application for Tally Prime data synchronization and BI",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Setup logging
setup_logging()

# Add middleware (order matters - first added = outermost layer)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(PerformanceMiddleware)
app.add_middleware(RequestLoggingMiddleware)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

# Mount static files for frontend UI
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_path / "assets")), name="assets")
    logger.info(f"Frontend assets mounted at /assets")


@app.get("/", tags=["Root"])
async def root():
    """Serve the main dashboard UI"""
    frontend_index = Path(__file__).parent.parent / "frontend" / "index.html"
    if frontend_index.exists():
        return FileResponse(frontend_index)
    else:
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "running",
            "docs": "/docs",
            "redoc": "/redoc",
            "ui": "Frontend not found. Please ensure frontend folder exists."
        }


@app.get("/index.html", tags=["UI"])
async def index_page():
    frontend_index = Path(__file__).parent.parent / "frontend" / "index.html"
    if frontend_index.exists():
        return FileResponse(frontend_index)
    return {"error": "Page not found"}


@app.get("/ledgers.html", tags=["UI"])
async def ledgers_page():
    """Serve the ledgers page"""
    return FileResponse(Path(__file__).parent.parent / "frontend" / "ledgers.html")


@app.get("/sync.html", tags=["UI"])
async def sync_page():
    """Serve the sync page"""
    sync_file = Path(__file__).parent.parent / "frontend" / "sync.html"
    if sync_file.exists():
        return FileResponse(sync_file)
    return {"error": "Page not found"}


@app.get("/vouchers.html", tags=["UI"])
async def vouchers_page():
    """Serve the vouchers page"""
    vouchers_file = Path(__file__).parent.parent / "frontend" / "vouchers.html"
    if vouchers_file.exists():
        return FileResponse(vouchers_file)
    return {"error": "Page not found"}


@app.get("/reports.html", tags=["UI"])
async def reports_page():
    """Serve the reports page"""
    reports_file = Path(__file__).parent.parent / "frontend" / "reports.html"
    if reports_file.exists():
        return FileResponse(reports_file)
    return {"error": "Page not found"}


@app.get("/groups.html", tags=["UI"])
async def groups_page():
    """Serve the groups page"""
    groups_file = Path(__file__).parent.parent / "frontend" / "groups.html"
    if groups_file.exists():
        return FileResponse(groups_file)
    return {"error": "Page not found"}


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
