from fastapi import APIRouter, Depends
from app.models.schemas import HealthResponse
from app.services.influx_service import InfluxService
from app.services.redis_service import RedisService
from app.config import get_settings
from datetime import datetime

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    settings = get_settings()
    influx_service = InfluxService()
    redis_service = RedisService()
    
    services = {}
    
    # Check InfluxDB
    try:
        influx_service.client.ping()
        services["influxdb"] = "healthy"
    except Exception:
        services["influxdb"] = "unhealthy"
    finally:
        influx_service.close()
    
    # Check Redis
    try:
        if redis_service.ping():
            services["redis"] = "healthy"
        else:
            services["redis"] = "unhealthy"
    except Exception:
        services["redis"] = "unhealthy"
    
    # Overall status
    status = "healthy" if all(v == "healthy" for v in services.values()) else "degraded"
    
    return HealthResponse(
        status=status,
        timestamp=datetime.utcnow(),
        services=services,
        version=settings.APP_VERSION
    )