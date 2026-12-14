from fastapi import FastAPI 
from backend.app.api.router import api_router
from backend.app.core.config import settings
from contextlib import asynccontextmanager

import logging

from backend.app.core.logging_config import setup_logging

setup_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("RootIQ startup initiated")

    yield

    logger.info("RootIQ shutdown initiated")



app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered production incident intelligence platform",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

logger.info("RootIQ application initialized")

@app.get("/")
def root():
    
    logger.info("Root endpoint accessed")
    
    return {
        "application": settings.APP_NAME,
        "message": "RootIQ backend is running"
    }
    
app.include_router(api_router, prefix=settings.API_V1_PREFIX)