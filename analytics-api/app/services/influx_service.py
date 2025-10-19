from influxdb_client import InfluxDBClient
from influxdb_client.client.query_api import QueryApi
from app.config import get_settings
from app.models.schemas import (
    LatencyStats, EndpointMetrics, TimeSeriesPoint,
    RequestVolumeResponse, ErrorRateResponse, LatencyResponse,
    ClientMetrics, DashboardSummary
)
from datetime import datetime, timedelta
from loguru import logger


class InfluxService:
    """Service for querying InfluxDB metrics"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = InfluxDBClient(
            url=self.settings.INFLUXDB_URL,
            token=self.settings.INFLUXDB_TOKEN,
            org=self.settings.INFLUXDB_ORG
        )
        self.query_api: QueryApi = self.client.query_api()
    
    def _build_time_range(self, hours: int = 1) -> str:
        """Build time range parameter"""
        return f"-{hours}h"
    
    async def get_dashboard_summary(self, hours: int = 24) -> DashboardSummary:
        """Get summary statistics for dashboard"""
        
        query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
        '''
        
        # Total requests
        total_query = query + '''
          |> filter(fn: (r) => r["_field"] == "latency_ms")
          |> count()
        '''
        
        # Average latency
        latency_query = query + '''
          |> filter(fn: (r) => r["_field"] == "latency_ms")
          |> mean()
        '''
        
        # Error count
        error_query = query + '''
          |> filter(fn: (r) => r["_field"] == "is_error")
          |> filter(fn: (r) => r["_value"] == 1)
          |> count()
        '''
        
        # Unique endpoints
        endpoint_query = query + '''
          |> filter(fn: (r) => r["_field"] == "latency_ms")
          |> group(columns: ["path"])
          |> count()
        '''
        
        try:
            total_result = self.query_api.query(total_query)
            latency_result = self.query_api.query(latency_query)
            error_result = self.query_api.query(error_query)
            endpoint_result = self.query_api.query(endpoint_query)
            
            total_requests = self._extract_single_value(total_result, 0)
            avg_latency = self._extract_single_value(latency_result, 0.0)
            error_count = self._extract_single_value(error_result, 0)
            unique_endpoints = len(endpoint_result[0].records) if endpoint_result and endpoint_result[0].records else 0
            
            error_rate = (error_count / total_requests * 100) if total_requests > 0 else 0.0
            
            return DashboardSummary(
                total_requests=int(total_requests),
                avg_latency=round(avg_latency, 2),
                error_rate=round(error_rate, 2),
                success_rate=round(100 - error_rate, 2),
                unique_endpoints=unique_endpoints,
                unique_clients=0,  # TODO: Calculate
                time_range=f"Last {hours} hours",
                last_updated=datetime.utcnow()
            )
        except Exception as e:
            logger.error(f"Error getting dashboard summary: {e}")
            raise
    
    async def get_request_volume(self, hours: int = 6, interval: str = "5m") -> RequestVolumeResponse:
        """Get request volume over time"""
        
        query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
          |> filter(fn: (r) => r["_field"] == "latency_ms")
          |> aggregateWindow(every: {interval}, fn: count, createEmpty: false)
        '''
        
        try:
            result = self.query_api.query(query)
            
            time_series = []
            total = 0
            
            for table in result:
                for record in table.records:
                    time_series.append(TimeSeriesPoint(
                        timestamp=record.get_time(),
                        value=float(record.get_value())
                    ))
                    total += int(record.get_value())
            
            return RequestVolumeResponse(
                total_requests=total,
                time_series=sorted(time_series, key=lambda x: x.timestamp),
                interval=interval
            )
        except Exception as e:
            logger.error(f"Error getting request volume: {e}")
            raise
    
    async def get_error_rate(self, hours: int = 24) -> ErrorRateResponse:
        """Get error rate statistics"""
        
        # Total requests
        total_query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
          |> filter(fn: (r) => r["_field"] == "latency_ms")
          |> count()
        '''
        
        # Errors by status category
        error_category_query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
          |> filter(fn: (r) => r["_field"] == "is_error")
          |> filter(fn: (r) => r["_value"] == 1)
          |> group(columns: ["status_category"])
          |> count()
        '''
        
        # Error rate over time
        error_timeseries_query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
          |> filter(fn: (r) => r["_field"] == "is_error")
          |> aggregateWindow(every: 10m, fn: sum, createEmpty: false)
        '''
        
        try:
            total_result = self.query_api.query(total_query)
            category_result = self.query_api.query(error_category_query)
            timeseries_result = self.query_api.query(error_timeseries_query)
            
            total_requests = self._extract_single_value(total_result, 0)
            
            by_status_category = {}
            error_count = 0
            for table in category_result:
                for record in table.records:
                    category = record.values.get("status_category", "unknown")
                    count = int(record.get_value())
                    by_status_category[category] = count
                    error_count += count
            
            time_series = []
            for table in timeseries_result:
                for record in table.records:
                    time_series.append(TimeSeriesPoint(
                        timestamp=record.get_time(),
                        value=float(record.get_value())
                    ))
            
            error_rate = (error_count / total_requests * 100) if total_requests > 0 else 0.0
            
            return ErrorRateResponse(
                total_requests=int(total_requests),
                error_count=error_count,
                error_rate=round(error_rate, 2),
                by_status_category=by_status_category,
                time_series=sorted(time_series, key=lambda x: x.timestamp)
            )
        except Exception as e:
            logger.error(f"Error getting error rate: {e}")
            raise
    
    async def get_latency_stats(self, hours: int = 1) -> LatencyResponse:
        """Get latency statistics"""
        
        query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
          |> filter(fn: (r) => r["_field"] == "latency_ms")
        '''
        
        # Overall stats
        stats_queries = {
            'mean': query + '|> mean()',
            'min': query + '|> min()',
            'max': query + '|> max()',
            'p50': query + '|> quantile(q: 0.50)',
            'p95': query + '|> quantile(q: 0.95)',
            'p99': query + '|> quantile(q: 0.99)'
        }
        
        try:
            stats = {}
            for key, q in stats_queries.items():
                result = self.query_api.query(q)
                stats[key] = self._extract_single_value(result, 0.0)
            
            overall = LatencyStats(
                avg=round(stats['mean'], 2),
                min=round(stats['min'], 2),
                max=round(stats['max'], 2),
                p50=round(stats['p50'], 2),
                p95=round(stats['p95'], 2),
                p99=round(stats['p99'], 2)
            )
            
            return LatencyResponse(overall=overall)
        except Exception as e:
            logger.error(f"Error getting latency stats: {e}")
            raise
    
    async def get_top_endpoints(self, criteria: str = "slowest", limit: int = 10, hours: int = 24) -> list[EndpointMetrics]:
        """Get top endpoints by criteria (slowest, most_used, most_errors)"""
        
        base_query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
        '''
        
        if criteria == "slowest":
            query = base_query + '''
              |> filter(fn: (r) => r["_field"] == "latency_ms")
              |> group(columns: ["path", "method"])
              |> mean()
              |> sort(desc: true)
            '''
        elif criteria == "most_used":
            query = base_query + '''
              |> filter(fn: (r) => r["_field"] == "latency_ms")
              |> group(columns: ["path", "method"])
              |> count()
              |> sort(desc: true)
            '''
        elif criteria == "most_errors":
            query = base_query + '''
              |> filter(fn: (r) => r["_field"] == "is_error")
              |> filter(fn: (r) => r["_value"] == 1)
              |> group(columns: ["path", "method"])
              |> count()
              |> sort(desc: true)
            '''
        else:
            raise ValueError(f"Invalid criteria: {criteria}")
        
        query += f'|> limit(n: {limit})'
        
        try:
            result = self.query_api.query(query)
            
            endpoints = []
            for table in result:
                for record in table.records:
                    # Get additional stats for this endpoint
                    path = record.values.get("path", "")
                    method = record.values.get("method", "")
                    
                    endpoint_stats = await self._get_endpoint_stats(path, method, hours)
                    endpoints.append(endpoint_stats)
            
            return endpoints[:limit]
        except Exception as e:
            logger.error(f"Error getting top endpoints: {e}")
            raise
    
    async def _get_endpoint_stats(self, path: str, method: str, hours: int) -> EndpointMetrics:
        """Get detailed stats for a specific endpoint"""
        
        base_query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
          |> filter(fn: (r) => r["path"] == "{path}")
          |> filter(fn: (r) => r["method"] == "{method}")
        '''
        
        count_query = base_query + '|> filter(fn: (r) => r["_field"] == "latency_ms") |> count()'
        avg_query = base_query + '|> filter(fn: (r) => r["_field"] == "latency_ms") |> mean()'
    async def _get_endpoint_stats(self, path: str, method: str, hours: int) -> EndpointMetrics:
        """Get detailed stats for a specific endpoint"""
        
        base_query = f'''
        from(bucket: "{self.settings.INFLUXDB_BUCKET}")
          |> range(start: {self._build_time_range(hours)})
          |> filter(fn: (r) => r["_measurement"] == "api_request")
          |> filter(fn: (r) => r["path"] == "{path}")
          |> filter(fn: (r) => r["method"] == "{method}")
        '''
        
        count_query = base_query + '|> filter(fn: (r) => r["_field"] == "latency_ms") |> count()'
        avg_query = base_query + '|> filter(fn: (r) => r["_field"] == "latency_ms") |> mean()'
        error_query = base_query + '|> filter(fn: (r) => r["_field"] == "is_error") |> filter(fn: (r) => r["_value"] == 1) |> count()'
        
        try:
            count_result = self.query_api.query(count_query)
            avg_result = self.query_api.query(avg_query)
            error_result = self.query_api.query(error_query)
            
            request_count = int(self._extract_single_value(count_result, 0))
            avg_latency = self._extract_single_value(avg_result, 0.0)
            error_count = int(self._extract_single_value(error_result, 0))
            
            error_rate = (error_count / request_count * 100) if request_count > 0 else 0.0
            
            return EndpointMetrics(
                path=path,
                method=method,
                request_count=request_count,
                avg_latency=round(avg_latency, 2),
                error_count=error_count,
                error_rate=round(error_rate, 2),
                success_rate=round(100 - error_rate, 2)
            )
        except Exception as e:
            logger.error(f"Error getting endpoint stats: {e}")
            return EndpointMetrics(
                path=path,
                method=method,
                request_count=0,
                avg_latency=0.0,
                error_count=0,
                error_rate=0.0,
                success_rate=100.0
            )
    
    def _extract_single_value(self, result, default=None):
        """Extract single value from query result"""
        try:
            if result and result[0].records:
                return result[0].records[0].get_value()
            return default
        except (IndexError, AttributeError):
            return default
    
    def close(self):
        """Close InfluxDB client"""
        self.client.close()