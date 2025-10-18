# apps/fleet/services/kafka_service.py
from confluent_kafka import Producer
import json
import logging

logger = logging.getLogger(__name__)

conf = {
    'bootstrap.servers': 'kafka:9092',  # ← Используйте имя сервиса Docker Compose
    'message.timeout.ms': 5000,         # Таймаут на отправку
}

producer = Producer(**conf)

def delivery_report(err, msg):
    if err is not None:
        logger.error(f'❌ Message delivery failed: {err}')
    else:
        logger.info(f'✅ Message delivered to {msg.topic()} [{msg.partition()}]')

def send_vehicle_update(vehicle_data):
    try:
        producer.produce(
            topic='vehicle-updates',
            key=str(vehicle_data.get('id')),
            value=json.dumps(vehicle_data),
            callback=delivery_report  # Отправка асинхронная
        )
        # НЕ используем flush()!
        producer.poll(0)  # Проверяем состояние брокера
    except Exception as e:
        logger.error(f'❌ Failed to queue message: {e}')