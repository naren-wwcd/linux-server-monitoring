from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )


class RamInfo(CamelModel):
    percent: float
    total_gb: float
    used_gb: float


class DiskInfo(CamelModel):
    percent: float
    total_gb: float
    used_gb: float
    free_gb: float


class NetworkInfo(CamelModel):
    sent_mb: float
    received_mb: float


class MetricRequestDto(CamelModel):
    hostname: str
    timestamp: datetime
    cpu_percent: float
    uptime_hours: float
    process_count: int
    ram: RamInfo
    disk: DiskInfo
    network: NetworkInfo


class ErrorResponse(CamelModel):
    status: int
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)


class ServerDto(CamelModel):
    id: int
    hostname: str
    status: Optional[str] = None


class MetricResponseDto(CamelModel):
    timestamp: datetime
    cpu_percent: float
    ram_percent: float
    disk_percent: float
    network_sent_mb: float
    network_received_mb: float


class MetricDetailResponse(CamelModel):
    id: int
    server_id: int
    timestamp: datetime
    cpu_percent: float
    ram_percent: float
    disk_percent: float
    network_sent_mb: float
    network_received_mb: float
    uptime_hours: float
    process_count: int
    ram_total_gb: float
    ram_used_gb: float
    disk_total_gb: float
    disk_used_gb: float
    disk_free_gb: float


class AlertResponseDto(CamelModel):
    id: int
    hostname: str
    type: str
    message: str
    status: str
    triggered_at: datetime
    resolved_at: Optional[datetime] = None
