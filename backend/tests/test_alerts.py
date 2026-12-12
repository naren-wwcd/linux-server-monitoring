from datetime import datetime
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Alert, Metric, Server
from app.services.alerts import evaluate_alerts

engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(bind=engine)

def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

@patch("app.services.alerts.get_latest_metric")
@patch("app.services.alerts.is_alive", return_value=True)
def test_cpu_high_triggers_and_resolves_without_duplicates(mock_alive, mock_metric):
    db = TestingSessionLocal()
    server = Server(hostname="ubuntu-vm-1", status="UP")
    db.add(server)
    db.commit()
    db.refresh(server)

    # 1. Breach CPU > 90% twice -> creates only ONE active alert
    mock_metric.return_value = Metric(
        server_id=server.id,
        cpu_percent=95.0,
        ram_percent=40.0,
        disk_percent=50.0,
        timestamp=datetime.now(),
    )
    evaluate_alerts(db)
    evaluate_alerts(db)

    active = db.query(Alert).filter(Alert.status == "ACTIVE").all()
    assert len(active) == 1
    assert active[0].type == "CPU_HIGH"

    # 2. Drop CPU below 90% -> auto-resolves the alert
    mock_metric.return_value = Metric(
        server_id=server.id,
        cpu_percent=45.0,
        ram_percent=40.0,
        disk_percent=50.0,
        timestamp=datetime.now(),
    )
    evaluate_alerts(db)

    assert db.query(Alert).filter(Alert.status == "ACTIVE").count() == 0
    resolved = db.query(Alert).filter(Alert.status == "RESOLVED").first()
    assert resolved is not None
    assert resolved.resolved_at is not None
    db.close()

@patch("app.services.alerts.get_latest_metric", return_value=None)
@patch("app.services.alerts.is_alive", return_value=False)
def test_server_down_triggers_when_heartbeat_expires(mock_alive, mock_metric):
    db = TestingSessionLocal()
    server = Server(hostname="ubuntu-vm-2", status="UP")
    db.add(server)
    db.commit()
    db.refresh(server)

    evaluate_alerts(db)

    active = db.query(Alert).filter(Alert.status == "ACTIVE").all()
    assert len(active) == 1
    assert active[0].type == "SERVER_DOWN"
    db.close()
