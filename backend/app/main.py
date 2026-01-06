import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.api.router import api_router
from backend.app.database.db import init_db
from backend.app.database.seed import seed_database


# Initialize database tables
init_db()


# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="REST API + Machine Learning for user behavior analytics and risk prediction",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Intelligent User Behavior Analytics API"}


@app.get("/")
async def root():
    return {
        "message": "Intelligent User Behavior Analytics API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    # Seed database on first run
    seed_database()

    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
