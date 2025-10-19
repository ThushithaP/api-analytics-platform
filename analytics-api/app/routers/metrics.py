from fastapi import APIRouter, Depends, Query, HTTPException
from app.models.schemas import (
    DashboardSummary, RequestVolumeResponse, ErrorRateResponse,
    LatencyResponse, TopEndpointsResponse, EndpointMetrics
)
from app.services.influx_service import InfluxService
from app.services.redis_service import RedisService
from app.config import get_settings
from loguru import logger

router = APIRouter(prefix="/api/v1/metrics", tags=["Metrics"])

def get_influx_service():
    service = InfluxService()
    try:
        yield service
    finally:
        service.close()


def get_redis_service():
    return RedisService()


@router.get("/dashboard", response_model=DashboardSummary)
async def get_dashboard_summary(
    hours: int = Query(24, ge=1, le=168, description="Time range in hours"),
    influx: InfluxService = Depends(get_influx_service),
    redis: RedisService = Depends(get_redis_service)
):
    """Get dashboard summary statistics"""
    
    cache_key = redis.build_cache_key("dashboard", hours)
    cached = redis.get(cache_key)
    
    if cached:
        return DashboardSummary(**cached)
    
    try:
        summary = await influx.get_dashboard_summary(hours)
        redis.set(cache_key, summary.model_dump(), ttl=60)  # 1 minute cache
        return summary
    except Exception as e:
        logger.error(f"Error getting dashboard summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/volume", response_model=RequestVolumeResponse)
async def get_request_volume(
    hours: int = Query(6, ge=1, le=168, description="Time range in hours"),
    interval: str = Query("5m", regex="^[0-9]+(s|m|h)$", description="Aggregation interval"),
    influx: InfluxService = Depends(get_influx_service),
    redis: RedisService = Depends(get_redis_service)
):
    """Get request volume over time"""
    
    cache_key = redis.build_cache_key("volume", hours, interval)
    cached = redis.get(cache_key)
    
    if cached:
        return RequestVolumeResponse(**cached)
    
    try:
        volume = await influx.get_request_volume(hours, interval)
        redis.set(cache_key, volume.model_dump(), ttl=120)  # 2 minute cache
        return volume
    except Exception as e:
        logger.error(f"Error getting request volume: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/errors", response_model=ErrorRateResponse)
async def get_error_rate(
    hours: int = Query(24, ge=1, le=168, description="Time range in hours"),
    influx: InfluxService = Depends(get_influx_service),
    redis: RedisService = Depends(get_redis_service)
):
    """Get error rate statistics"""
    
    cache_key = redis.build_cache_key("errors", hours)
    cached = redis.get(cache_key)
    
    if cached:
        return ErrorRateResponse(**cached)
    
    try:
        errors = await influx.get_error_rate(hours)
        redis.set(cache_key, errors.model_dump(), ttl=120)
        return errors
    except Exception as e:
        logger.error(f"Error getting error rate: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/latency", response_model=LatencyResponse)
async def get_latency_stats(
    hours: int = Query(1, ge=1, le=168, description="Time range in hours"),
    influx: InfluxService = Depends(get_influx_service),
    redis: RedisService = Depends(get_redis_service)
):
    """Get latency statistics including percentiles"""
    
    cache_key = redis.build_cache_key("latency", hours)
    cached = redis.get(cache_key)
    
    if cached:
        return LatencyResponse(**cached)
    
    try:
        latency = await influx.get_latency_stats(hours)
        redis.set(cache_key, latency.model_dump(), ttl=60)
        return latency
    except Exception as e:
        logger.error(f"Error getting latency stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/endpoints/top", response_model=TopEndpointsResponse)
async def get_top_endpoints(
    criteria: str = Query("slowest", regex="^(slowest|most_used|most_errors)$"),
    limit: int = Query(10, ge=1, le=50),
    hours: int = Query(24, ge=1, le=168),
    influx: InfluxService = Depends(get_influx_service),
    redis: RedisService = Depends(get_redis_service)
):
    """Get top endpoints by criteria (slowest, most_used, most_errors)"""
    
    cache_key = redis.build_cache_key("top_endpoints", criteria, limit, hours)
    cached = redis.get(cache_key)
    
    if cached:
        return TopEndpointsResponse(**cached)
    
    try:
        endpoints = await influx.get_top_endpoints(criteria, limit, hours)
        response = TopEndpointsResponse(
            endpoints=endpoints,
            criteria=criteria,
            limit=limit
        )
        redis.set(cache_key, response.model_dump(), ttl=180)  # 3 minute cache
        return response
    except Exception as e:
        logger.error(f"Error getting top endpoints: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/cache")
async def clear_cache(
    pattern: str = Query("*", description="Pattern to match cache keys"),
    redis: RedisService = Depends(get_redis_service)
):
    """Clear cache (admin endpoint)"""
    
    try:
        count = redis.clear_pattern(pattern)
        return {"message": f"Cleared {count} cache keys", "pattern": pattern}
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))