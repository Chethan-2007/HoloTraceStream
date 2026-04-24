from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "HoloTrace"
    log_level: str = "INFO"

    influx_url: str = "http://localhost:8086"
    influx_token: str = "holotrace-dev-token"
    influx_org: str = "holotrace"
    influx_bucket: str = "telemetry"

    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "traces"
    minio_secure: bool = False

    anomaly_contamination: float = 0.05
    anomaly_min_points: int = 30


settings = Settings()
