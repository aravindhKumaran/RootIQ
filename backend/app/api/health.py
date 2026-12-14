from fastapi import APIRouter 
import logging 

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)

@router.get("/")
def health_check():
    
    logger.info("Health check requested")

    return {
        "status": "healthy",
        "application": "RootIQ"
    }
