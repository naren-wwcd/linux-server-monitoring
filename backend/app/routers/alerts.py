from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.schemas import AlertResponseDto
from app.services.alerts import get_active_alerts
from app.database import get_db

router = APIRouter(prefix="/api/alerts", tags=["Alerts"]) 
@router.get("", response_model=list[AlertResponseDto])
def active_alert(db:Session=Depends(get_db)):
    return get_active_alerts(db)