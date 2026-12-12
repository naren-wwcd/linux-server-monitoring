from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import ServerDto,MetricResponseDto,MetricDetailResponse
from app.services.servers import get_all_servers,get_server
from app.services.metrics import get_latest_metric,get_metric_history

router=APIRouter(prefix="/api/servers", tags=["Servers"])

@router.get("",response_model=list[ServerDto])
def list_servers(db:Session=Depends(get_db)):
    return get_all_servers(db)

@router.get("/{id}", response_model=ServerDto)
def read_server(id:int,db:Session=Depends(get_db)):
    return get_server(db,id)

@router.get("/{id}/metrics", response_model=MetricDetailResponse)
def read_latest_metric(id:int,db:Session=Depends(get_db)):
    metric=get_latest_metric(db,id)
    if not metric:
        raise HTTPException(status_code=404, detail=f"No metrics found for server with id {id}")
    return metric

@router.get("/{id}/metrics/history", response_model=list[MetricResponseDto])
def read_metric_history(id:int,range: str = Query(default="24h"),db: Session = Depends(get_db)):
    return get_metric_history(db,id,range)
