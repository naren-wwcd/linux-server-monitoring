import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine, sessionLocal
from app import models
from app.services.alerts import evaluate_alerts
from app.routers import servers, alerts, metrics

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def alert_scheduler():
    while True:
        db = sessionLocal()
        try:
            evaluate_alerts(db)
        except Exception as e:
            logger.error(f"Error evaluating alerts: {e}")
        finally:
            db.close()
        await asyncio.sleep(15)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Creating database tables if they do not exist...")
    Base.metadata.create_all(bind=engine)
    task = asyncio.create_task(alert_scheduler())
    yield
    task.cancel()

app = FastAPI(title="Linux Server Monitoring API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8082",
        "http://localhost:5173",
        "http://127.0.0.1:8082",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(servers.router)
app.include_router(alerts.router)
app.include_router(metrics.router)
