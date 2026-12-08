import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    mqtt_broker: str = "mosquitto"
    kafka_bootstrap: str = "kafka:9092"
    database_url: str = "postgresql+asyncpg://mcc:mcc_password@timescaledb:5432/mcc_sim"
    otel_endpoint: str = "http://otel-collector:4317"

    class Config:
        env_file = ".env"

settings = Settings()
