from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class LatencyStats(BaseModel):
    """Latency statistics"""
    avg: float = Field(description="Average latency in ms")
    min: float = Field(description="Minimum latency in ms")
    max: float = Field(description="Maximum latency in ms")
    p50: float = Field(description="50th percentile (median)")
    p95: float = Field(description="95th percentile")
    p99: float = Field(description="99th percentile")


class EndpointMetrics(BaseModel):
    """Metrics for a specific endpoint"""
    path: str
    method: str
    request_count: int
    avg_latency: float
    error_count: int
    error_rate: float
    success_rate: float


class TimeSeriesPoint(BaseModel):
    """Single time-series data point"""
    timestamp: datetime
    value: float
    tags: Optional[dict[str, str]] = None


class RequestVolumeResponse(BaseModel):
    """Request volume over time"""
    total_requests: int
    time_series: list[TimeSeriesPoint]
    interval: str


class ErrorRateResponse(BaseModel):
    """Error rate statistics"""
    total_requests: int
    error_count: int
    error_rate: float
    by_status_category: dict[str, int]
    time_series: list[TimeSeriesPoint]


class TopEndpointsResponse(BaseModel):
    """Top endpoints by criteria"""
    endpoints: list[EndpointMetrics]
    criteria: str
    limit: int


class LatencyResponse(BaseModel):
    """Latency statistics"""
    overall: LatencyStats
    by_endpoint: Optional[list[EndpointMetrics]] = None
    time_series: Optional[list[TimeSeriesPoint]] = None


class ClientMetrics(BaseModel):
    """Metrics for a specific client"""
    client_id: str
    request_count: int
    avg_latency: float
    error_count: int
    error_rate: float
    most_used_endpoints: list[str]


class DashboardSummary(BaseModel):
    """Summary statistics for dashboard"""
    total_requests: int
    avg_latency: float
    error_rate: float
    success_rate: float
    unique_endpoints: int
    unique_clients: int
    time_range: str
    last_updated: datetime


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    services: dict[str, str]
    version: str