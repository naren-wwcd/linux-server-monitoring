from sqlalchemy.orm import Session
from app.schemas import ServerDto
from fastapi import HTTPException
from app.models import Server
import logging
from app.redis_client import redis_client

logger=logging.getLogger(__name__)

def is_alive(server_id:int)-> bool:
    return bool(redis_client.exists(f"heartbeat:{server_id}"))

def convert_to_dto(server:Server)->ServerDto:
    live_status="UP" if is_alive(server.id) else "DOWN"
    return ServerDto(id=server.id,hostname=server.hostname,status=live_status)

def get_all_servers(db:Session)->list[ServerDto]:
    servers=db.query(Server).all()

    return [convert_to_dto(s) for s in servers]

def get_server(db:Session,server_id:int)-> ServerDto:
    server=db.query(Server).filter(Server.id==server_id).first()

    if not server:
        raise HTTPException(status_code=404,detail=f"Server with id {server_id} not found")
    return convert_to_dto(server)