# 🚀 API Analytics Platform

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)]()
[![License](https://img.shields.io/badge/license-MIT-blue)]()
[![Java](https://img.shields.io/badge/Java-17-orange)]()
[![Python](https://img.shields.io/badge/Python-3.11-blue)]()
[![React](https://img.shields.io/badge/React-18-61dafb)]()

> Real-time API monitoring and analytics platform with comprehensive metrics collection, time-series storage, and interactive visualizations.

![Dashboard Preview](docs/images/dashboard-preview.png)

---

## 🏗️ Architecture Overview

┌─────────────┐
│ Dashboard │ React + TypeScript + TailwindCSS
│ (Port 80) │ Real-time metrics visualization
└──────┬──────┘
│ HTTP (Nginx Proxy)
↓
┌─────────────┐
│ Analytics │ FastAPI + Redis Cache
│ API │ Aggregation & caching layer
│ (Port 8000) │
└──────┬──────┘
│ Flux Queries
↓
┌─────────────┐ ┌──────────────┐
│ InfluxDB │←───│ Kafka │
│ (Port 8086) │ │ Consumer │
│ Time-Series │ └──────┬───────┘
└─────────────┘ │ Async Processing
↓
┌────────────────┐
│ Kafka │
│ (Port 9093) │
└────────┬───────┘
│ Message Queue
↓
┌────────────────┐
│ API Gateway │ Spring Boot
│ (Port 7070) │ Request interception
└────────┬───────┘
│
↓
┌────────────────┐
│ External API │
└────────────────┘


---

## 🚀 Quick Start

### 🧩 Prerequisites

- Docker & Docker Compose
- Minimum 8GB RAM
- 10GB free disk space

### ⚙️ Installation

```bash
# Clone the repository
git clone https://github.com/ThushithaP/api-analytics-platform.git
cd api-analytics-platform

# Make helper scripts executable
chmod +x start.sh generate-traffic.sh

# Start all containers
./start.sh

📊 Generate Test Data
# Send 100 test requests through the gateway
./generate-traffic.sh 100 7070

🌐 Access the Platform
Service	URL	Credentials
Dashboard (Frontend)	http://localhost:2200
	-
Analytics API (FastAPI)	http://localhost:8000/docs
	-
Gateway (Spring Boot)	http://localhost:7070
	-
InfluxDB	http://localhost:8086
	admin / adminpassword
Kafka UI (Optional)	http://localhost:8090
	-
📈 Features
✅ Metrics Collected

Request Volume (per endpoint)

Latency (P50 / P95 / P99)

Error Rates (4xx / 5xx)

Success Rates (2xx)

Client Tracking (IP, User-Agent)

Cache Performance (Redis)

🧭 Dashboard Highlights

Real-time Updates (auto refresh)

Light / Dark Mode

Responsive Charts & Tables

Time Range Selector (1h / 6h / 24h / 7d)

Interactive Recharts Graphs

Manual Refresh Control

🛠️ Tech Stack
🧩 Backend

Spring Boot 3.2 — API Gateway

Apache Kafka 7.5 — Message Broker

FastAPI (Python 3.11) — Analytics Microservice

InfluxDB 2.7 — Time-Series Database

Redis 7 — Cache Layer

🎨 Frontend

React 18 + TypeScript

Vite — Build Tool

TailwindCSS 4 — Styling

Recharts — Visualization

Nginx — Production Web Server

⚙️ DevOps

Docker & Docker Compose

Health Checks + Multi-stage Builds

Bridge Network (analytics-network)

📁 Project Structure
api-analytics-platform/
├── gateway/                    # Spring Boot Gateway
│   ├── src/main/java/com/thynex/gateway/
│   │   ├── config/
│   │   ├── filter/
│   │   ├── model/
│   │   └── service/
│   ├── pom.xml
│   └── Dockerfile
│
├── analytics-api/              # FastAPI Service
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── routers/
│   │   └── services/
│   ├── requirements.txt
│   └── Dockerfile
│
├── kafka-consumer/             # Python Kafka Consumer
│   ├── consumer.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── dashboard/                  # React + Vite Frontend
│   ├── src/
│   ├── vite.config.js
│   ├── nginx.conf
│   ├── package.json
│   └── Dockerfile
│
├── docs/                       # Documentation
│   ├── ARCHITECTURE.md
│   ├── GETTING_STARTED.md
│   ├── API_DOCUMENTATION.md
│   └── DEPLOYMENT.md
│
├── docker-compose.yml
├── start.sh
├── generate-traffic.sh
└── README.md

⚙️ Configuration
🧩 Gateway (gateway/src/main/resources/application.yml)
spring:
  kafka:
    bootstrap-servers: kafka:9093

server:
  port: 7070

🧠 Analytics API (analytics-api/app/config.py)
INFLUXDB_URL = "http://influxdb:8086"
REDIS_HOST = "redis"
REDIS_CACHE_TTL = 300

💻 Frontend (dashboard/.env)
VITE_API_URL=http://localhost:8000

🧪 Testing
# Backend tests
cd gateway && mvn test
cd analytics-api && pytest

# Frontend tests
cd dashboard && npm test

🔄 Load Testing
./generate-traffic.sh 1000 7070
curl http://localhost:8000/api/v1/metrics/dashboard?hours=1

🧩 Troubleshooting
❌ Services Not Starting
docker compose logs -f

⚠️ Gateway Can't Connect to Kafka
docker exec -it gateway ping kafka

🔍 Verify Kafka Messages
docker exec -it kafka kafka-console-consumer \
  --bootstrap-server localhost:9093 \
  --topic api-metrics \
  --from-beginning \
  --max-messages 5

🚢 Deployment
Docker Swarm
docker stack deploy -c docker-compose.yml analytics

Kubernetes
kubectl apply -f k8s/

Cloud Options
Service	Suggested Platform
Gateway	AWS ECS / GCP Cloud Run
Analytics API	Render / Heroku
Dashboard	Vercel / Netlify
Kafka	Confluent Cloud
InfluxDB	InfluxDB Cloud
Redis	Redis Cloud
🤝 Contributing

Contributions are welcome!
Please read CONTRIBUTING.md
 before submitting a pull request.

Fork the repo

Create your feature branch

Commit your changes

Push and open a PR 🚀

📝 License

This project is licensed under the MIT License — see LICENSE
.

🙏 Acknowledgments

Spring Boot

FastAPI

Apache Kafka

InfluxDB

React

TailwindCSS

📧 Contact

Your Name
📩 your.thushithasenarath@gmail.com


Project Link: https://github.com/ThushithaP/api-analytics-platform
