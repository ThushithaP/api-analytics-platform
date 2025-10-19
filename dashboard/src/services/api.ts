import axios from 'axios';
import type {
  DashboardSummary,
  RequestVolumeResponse,
  ErrorRateResponse,
  LatencyResponse,
  TopEndpointsResponse,
} from '@/types';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 10000,
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add API key if needed
    const apiKey = import.meta.env.VITE_API_KEY;
    if (apiKey) {
      config.headers['X-API-Key'] = apiKey;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export const analyticsApi = {
  // Dashboard summary
  getDashboardSummary: async (hours: number = 24): Promise<DashboardSummary> => {
    const { data } = await api.get(`/api/v1/metrics/dashboard`, {
      params: { hours },
    });
    return data;
  },

  // Request volume
  getRequestVolume: async (
    hours: number = 6,
    interval: string = '5m'
  ): Promise<RequestVolumeResponse> => {
    const { data } = await api.get(`/api/v1/metrics/volume`, {
      params: { hours, interval },
    });
    return data;
  },

  // Error rate
  getErrorRate: async (hours: number = 24): Promise<ErrorRateResponse> => {
    const { data } = await api.get(`/api/v1/metrics/errors`, {
      params: { hours },
    });
    return data;
  },

  // Latency stats
  getLatencyStats: async (hours: number = 1): Promise<LatencyResponse> => {
    const { data } = await api.get(`/api/v1/metrics/latency`, {
      params: { hours },
    });
    return data;
  },

  // Top endpoints
  getTopEndpoints: async (
    criteria: 'slowest' | 'most_used' | 'most_errors' = 'slowest',
    limit: number = 10,
    hours: number = 24
  ): Promise<TopEndpointsResponse> => {
    const { data } = await api.get(`/api/v1/metrics/endpoints/top`, {
      params: { criteria, limit, hours },
    });
    return data;
  },

  // Health check
  checkHealth: async (): Promise<{ status: string; services: Record<string, string> }> => {
    const { data } = await api.get('/health');
    return data;
  },
};

export default api;