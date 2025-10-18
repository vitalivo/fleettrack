# backend-fastapi/main.py
from fastapi import FastAPI, WebSocket, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio
import logging

# Явно импортируем здесь, чтобы избежать проблем в асинхронной задаче
from confluent_kafka import Consumer, KafkaException

# Локальные модули (предполагается, что они есть)
from database import get_db
import models, schemas

app = FastAPI(title="FleetTrack Tracking Service")

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Активные WebSocket-подключения
active_connections = []

@app.websocket("/ws/tracking/{vehicle_id}")
async def tracking_endpoint(websocket: WebSocket, vehicle_id: int):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()  # text, не json
            logger.info(f"Received from vehicle {vehicle_id}: {data}")
            # Рассылаем всем, кроме отправителя
            for conn in active_connections:
                if conn != websocket:
                    await conn.send_text(data)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        if websocket in active_connections:
            active_connections.remove(websocket)

# Простой эндпоинт для теста
@app.post("/api/location", response_model=schemas.LocationUpdateResponse)
async def create_location(update: schemas.LocationUpdateCreate, db: AsyncSession = Depends(get_db)):
    return {
        **update.dict(),
        "id": 1,
        "timestamp": "2025-10-17T18:00:00Z"
    }

@app.get("/")
def read_root():
    return {"service": "FleetTrack FastAPI Tracking Service", "status": "running"}

# === Kafka Consumer ===
async def kafka_consumer():
    conf = {
        'bootstrap.servers': 'localhost:9092',
        'group.id': 'fleettrack-tracking-group',
        'auto.offset.reset': 'earliest'
    }

    consumer = None
    try:
        consumer = Consumer(**conf)
        consumer.subscribe(['vehicle-updates'])
        logger.info("Kafka consumer started, waiting for messages...")

        while True:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                await asyncio.sleep(0.1)
                continue

            if msg.error():
                logger.error(f"Kafka error: {msg.error()}")
                continue

            try:
                value = msg.value().decode('utf-8')
                logger.info(f"Kafka message received: {value}")

                # Рассылаем через все активные WebSocket-соединения
                for conn in active_connections:
                    await conn.send_text(value)  # Отправляем как текст

            except Exception as e:
                logger.error(f"Error processing Kafka message: {e}")

    except Exception as e:
        logger.error(f"Fatal Kafka consumer error: {e}")
    finally:
        if consumer is not None:
            consumer.close()

# Запуск consumer при старте
@app.on_event("startup")
async def startup_event():
    logger.info("Starting up FastAPI and Kafka consumer...")
    asyncio.create_task(kafka_consumer())