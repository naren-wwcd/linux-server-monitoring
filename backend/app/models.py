from sqlalchemy import Column,Integer,Float,String,DateTime,ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Alert(Base):
    __tablename__="alerts"
    id=Column(Integer,primary_key=True,index=True)
    type=Column(String)
    message=Column(String)
    status=Column(String)
    server_id=Column(Integer,ForeignKey("servers.id"),nullable=False)
    server=relationship("Server", back_populates="alerts")
    triggered_at=Column(DateTime)
    resolved_at=Column(DateTime)
    @property
    def hostname(self):
        return self.server.hostname

class Metric(Base):
    __tablename__ = "metrics"
    id=Column(Integer,primary_key=True,index=True)
    process_count=Column(Integer)
    timestamp=Column(DateTime)
    cpu_percent=Column(Float)
    ram_percent=Column(Float)
    disk_percent=Column(Float) 
    network_sent_mb=Column(Float)
    network_received_mb=Column(Float)
    uptime_hours=Column(Float)
    ram_total_gb=Column(Float)
    ram_used_gb=Column(Float)
    disk_total_gb=Column(Float)
    disk_used_gb=Column(Float)
    disk_free_gb=Column(Float) 
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False)
    server = relationship("Server", back_populates="metrics")

class Server(Base):
    __tablename__ = "servers"
    id=Column(Integer,primary_key=True,index=True)
    hostname=Column(String,nullable=Float,unique=True)
    status=Column(String)
    alerts = relationship("Alert", back_populates="server")
    metrics = relationship("Metric", back_populates="server")
