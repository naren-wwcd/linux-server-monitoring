import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import Alert, Server
from app.schemas import AlertResponseDto
from app.services.servers import is_alive
from app.services.metrics import get_latest_metric

logger = logging.getLogger(__name__)

CPU_THRESHOLD = 90.0
RAM_THRESHOLD = 90.0
DISK_THRESHOLD = 90.0


def evaluate_alerts(db: Session) -> None:
    servers = db.query(Server).all()
    for server in servers:
        _check_heartbeat(db, server)
        _check_thresholds(db, server)


def _check_heartbeat(db: Session, server: Server) -> None:
    alive = is_alive(server.id)
    _evaluate_condition(
        db,
        server,
        "SERVER_DOWN",
        not alive,
        f"{server.hostname} is not responding",
    )


def _check_thresholds(db: Session, server: Server) -> None:
    latest = get_latest_metric(db, server.id)
    if not latest:
        return

    _evaluate_condition(
        db,
        server,
        "CPU_HIGH",
        latest.cpu_percent > CPU_THRESHOLD,
        f"CPU usage at {latest.cpu_percent}% on {server.hostname}",
    )
    _evaluate_condition(
        db,
        server,
        "RAM_HIGH",
        latest.ram_percent > RAM_THRESHOLD,
        f"RAM usage at {latest.ram_percent}% on {server.hostname}",
    )
    _evaluate_condition(
        db,
        server,
        "DISK_HIGH",
        latest.disk_percent > DISK_THRESHOLD,
        f"Disk usage at {latest.disk_percent}% on {server.hostname}",
    )


def _evaluate_condition(
    db: Session, server: Server, alert_type: str, breached: bool, message: str
) -> None:
    existing = (
        db.query(Alert)
        .filter(
            Alert.server_id == server.id,
            Alert.type == alert_type,
            Alert.status == "ACTIVE",
        )
        .first()
    )

    if breached:
        if not existing:
            alert = Alert(
                server_id=server.id,
                type=alert_type,
                message=message,
                status="ACTIVE",
                triggered_at=datetime.now(),
            )
            db.add(alert)
            db.commit()
            logger.warning(f"Alert triggered: {alert_type} for server {server.hostname}")
    else:
        if existing:
            existing.status = "RESOLVED"
            existing.resolved_at = datetime.now()
            db.commit()
            logger.info(f"Alert resolved: {alert_type} for server {server.hostname}")


def get_active_alerts(db: Session) -> list[AlertResponseDto]:
    alerts = db.query(Alert).filter(Alert.status == "ACTIVE").all()
    return [AlertResponseDto.model_validate(a) for a in alerts]
