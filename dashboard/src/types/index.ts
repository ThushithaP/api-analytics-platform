export interface DashboardSummary {
  total_requests: number;
  avg_latency: number;
  error_rate: number;
  success_rate: number;
  unique_endpoints: number;
  unique_clients: number;
  time_range: string;
  last_updated: string;
}

export interface TimeSeriesPoint {
  timestamp: string;
  value: number;
  tags?: Record<string, string>;
}

export interface RequestVolumeResponse {
  total_requests: number;
  time_series: TimeSeriesPoint[];
  interval: string;
}

export interface ErrorRateResponse {
  total_requests: number;
  error_count: number;
  error_rate: number;
  by_status_category: Record<string, number>;
  time_series: TimeSeriesPoint[];
}

export interface LatencyStats {
  avg: number;
  min: number;
  max: number;
  p50: number;
  p95: number;
  p99: number;
}

export interface LatencyResponse {
  overall: LatencyStats;
  by_endpoint?: EndpointMetrics[];
  time_series?: TimeSeriesPoint[];
}

export interface EndpointMetrics {
  path: string;
  method: string;
  request_count: number;
  avg_latency: number;
  error_count: number;
  error_rate: number;
  success_rate: number;
}

export interface TopEndpointsResponse {
  endpoints: EndpointMetrics[];
  criteria: string;
  limit: number;
}

export type TimeRange = '1h' | '6h' | '24h' | '7d';
export type RefreshInterval = 5000 | 10000 | 30000 | 60000;