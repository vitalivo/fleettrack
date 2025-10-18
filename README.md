# 🚗 FleetTrack — Система управления автопарком в реальном времени

Полноценная fullstack-система для управления автопарком, разработанная с нуля.  
Использует современные технологии: **Django**, **React**, **FastAPI**, **Kafka**, **WebSockets**, **Docker Compose**.

Система масштабируема, оптимизирована под нагрузку и готова к внедрению в бизнес.

## 🌟 Функционал

- Управление водителями и транспортными средствами
- JWT-аутентификация и безопасность
- Real-time обновления через Kafka и WebSockets
- Админка Django с удобным интерфейсом
- REST API (DRF + FastAPI)
- Микросервисная архитектура

## 🛠️ Технологический стек

| Категория       | Технологии |
|----------------|-----------|
| **Backend**     | Python, Django, DRF, FastAPI, Celery, PostgreSQL, Redis, Kafka |
| **Frontend**    | React, Vite, TypeScript, Tailwind CSS |
| **Инфраструктура** | Docker, Docker Compose, WSL2 |
| **Архитектура** | Event-driven, микросервисы, real-time |
| **DevOps**      | CI/CD, контейнеризация, мониторинг |

---

## 📦 Запуск

```bash
docker compose up --build

Доступ:

Frontend: http://localhost:3000
Django Admin: http://localhost:8000/admin
FastAPI Docs: http://localhost:8001/docs
AKHQ (Kafka UI): http://localhost:8080
