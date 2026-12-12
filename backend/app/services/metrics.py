import json
import logging
from datetime import datetime
from datetime import timedelta
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models import Server,Metric
from app.schemas import MetricRequestDto,MetricResponseDto
from app.redis_client import redis_client

logger=logging.getLogger(__name__)

def get_latest_metric(db: Session, server_id: int) -> Optional[Metric]:
    cache_key = f"latest_metric:{server_id}"
    try:
        cached_json = redis_client.get(cache_key)
        if cached_json:
            logger.info(f"Cache hit for server {server_id}")
            data=json.loads(cached_json)
            data["timestamp"]=datetime.fromisoformat(data["timestamp"])
            return Metric(**data)
    except Exception as e:
        logger.error(f"Failed to read metric from Redis for server {server_id}: {e}")

    db.query(Metric).filter(Metric.server_id==server_id).order_by(Metric.timestamp.desc()).first()

def save_metric(db: Session, data: MetricRequestDto) -> Metric:

    rate_limit_key = f"rate_limit:{data.hostname}"
    count = redis_client.incr(rate_limit_key)
    if count==1:
        redis_client.expire(rate_limit_key,10)
    if count > 2:
        raise HTTPException(status_code=429, detail=f"Too many requests from {data.hostname}")

    server=db.query(Server).filter(Server.hostname==data.hostname).first()
    if not server:
        server = Server(hostname=data.hostname, status="UP")
        db.add(server)
        db.commit()
        db.refresh(server)

    metric=Metric(server_id=server.id,timestamp=data.timestamp, cpu_percent=data.cpu_percent, uptime_hours=data.uptime_hours, process_count=data.process_count,ram_percent=data.ram.percent, ram_total_gb=data.ram.total_gb, ram_used_gb=data.ram.used_gb,disk_percent=data.disk.percent, disk_total_gb=data.disk.total_gb, disk_used_gb=data.disk.used_gb, disk_free_gb=data.disk.free_gb,network_sent_mb=data.network.sent_mb, network_received_mb=data.network.received_mb)
    db.add(metric)
    db.commit()
    db.refresh(metric)

    try:
        payload={"id": metric.id, "server_id": metric.server_id, "cpu_percent": metric.cpu_percent, "ram_percent": metric.ram_percent, "disk_percent": metric.disk_percent, "network_sent_mb": metric.network_sent_mb, "network_received_mb": metric.network_received_mb, "uptime_hours": metric.uptime_hours, "process_count": metric.process_count, "ram_total_gb": metric.ram_total_gb, "ram_used_gb": metric.ram_used_gb, "disk_total_gb": metric.disk_total_gb, "disk_used_gb": metric.disk_used_gb, "disk_free_gb": metric.disk_free_gb, "timestamp": metric.timestamp.isoformat()}
        redis_client.set(f"latest_metric:{server.id}",json.dumps(payload)) 
        redis_client.set(f"heartbeat:{server.id}", "alive", ex=30)

    except Exception as e:
        logger.error(f"Failed to cache metric in Redis for server {server.id}: {e}")

    return metric

def resolve_cutoff(range_str: Optional[str]) -> datetime:
    if range_str=="7d":
        return datetime.now()-timedelta(days=7)
    elif range_str=="30d":
        return datetime.now()-timedelta(days=30)
    else:
        return datetime.now()-timedelta(hours=24)

def get_metric_history(db: Session, server_id: int, range_str: Optional[str] = None) -> list[MetricResponseDto]:
    if range_str is None:
        metric=db.query(Metric).filter(Metric.server_id==server_id).order_by(Metric.timestamp.asc()).all()
    else:
        cutoff=resolve_cutoff(range_str)
        metric=db.query(Metric).filter(Metric.server_id == server_id, Metric.timestamp > cutoff).order_by(Metric.timestamp.asc()).all()
    return [MetricResponseDto.model_validate(m) for m in metric]

