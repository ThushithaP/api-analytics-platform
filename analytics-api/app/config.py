from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "API Analytics Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # InfluxDB
    INFLUXDB_URL: str = "http://localhost:8086"
    INFLUXDB_TOKEN: str = "my-super-secret-auth-token"
    INFLUXDB_ORG: str = "my-org"
    INFLUXDB_BUCKET: str = "api-metrics"
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str | None = None
    REDIS_CACHE_TTL: int = 300  # 5 minutes
    
    # API Security
    API_KEY_HEADER: str = "X-API-Key"
    VALID_API_KEYS: list[str] = ["dev-key-123", "test-key-456"]
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:2200", "http://localhost:5173"]
    
    # Query Limits
    MAX_QUERY_RANGE_HOURS: int = 168  # 7 days
    DEFAULT_LIMIT: int = 100
    MAX_LIMIT: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()