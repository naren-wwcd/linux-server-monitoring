from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.schemas import MetricDetailResponse,MetricRequestDto
from app.database import get_db
from app.services.metrics import save_metric

router = APIRouter(prefix="/api/metrics", tags=["Metrics"]) 
@router.post("", response_model=MetricDetailResponse, status_code=201) 
def add_metric(dto: MetricRequestDto,db:Session=Depends(get_db)):
    return save_metric(db, dto)