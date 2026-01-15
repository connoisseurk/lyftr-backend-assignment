# 🚀 Lyftr Backend Assignment

A production-ready, containerized FastAPI backend service built to handle webhook ingestion, message storage using SQLite, and health monitoring.

## 📌 Features

* ⚡ **FastAPI backend** (Python 3.11)
* 🐳 **Dockerized setup** (Docker Compose)
* 🔐 **HMAC Security** (SHA256 Validation)
* 💾 **SQLite Persistence** (Data survives restarts)
* 🩺 **Health check endpoints** (live & ready)
* 📊 **Stats & metrics endpoints**
* 📖 **Auto-generated Swagger Docs**

## 🛠 Tech Stack
* Python 3.11
* FastAPI
* Pydantic v2
* Uvicorn
* SQLite
* Docker & Docker Compose

## 📂 Project Structure
```text
lyftr-backend/
├── app/
│   ├── main.py          # FastAPI app & routes
│   ├── storage.py       # DB operations
│   ├── models.py        # DB Init & Schema
│   └── ...
├── Dockerfile
├── docker-compose.yml
├── Makefile             # Shortcut commands
├── requirements.txt
└── README.md

▶️ How to Run the Project 

Prerequisites 

. Docker Desktop installed & running 

Build & Run

You can use the provided Makefile or Docker commands:

# Option 1: Using Make (Recommended)
make up

# Option 2: Using Docker Compose directly
docker compose up -d --build

Verify

Check if the container is running: docker ps

The API will be available at: http://localhost:8000🌐 

API Documentation

Once running, open the interactive dashboard:

Swagger UI: http://localhost:8000/docs

OpenAPI JSON: http://localhost:8000/openapi.json🔍 

Method , Endpoint ,      Description
GET,     /health/live,   Liveness probe (returns 200 OK)

GET,    /health/ready,   Readiness probe (checks DB connection)

📩 Webhook

Endpoint: POST /webhook

Header: X-Signature: HMAC-SHA256 of the request body using WEBHOOK_SECRET.

Body Example:

{
  "message_id": "msg_123",
  "from": "+919876543210",
  "to": "+918765432109",
  "text": "Hello Lyftr Backend",
  "ts": "2025-01-15T10:00:00Z"
}

Method,    Endpoint,      Description
GET,       /messages,     "List messages (supports limit, offset, from, since)"

GET,       /stats,        "Analytics (total count, top senders)"

GET,      /metrics,        Prometheus-style metrics



Design Decisions

1. Security: Implemented HMAC-SHA256 validation to ensure only authorized requests are processed. Invalid signatures return 401.

2. Idempotency: Used message_id as the Primary Key in SQLite. Duplicate IDs are caught gracefully, returning 200 OK without re-inserting data.

3. Pagination: Implemented using standard SQL LIMIT and OFFSET for efficient data retrieval.

🛠 Setup Used (AI Disclosure)

IDE: VS Code

AI Tools: Used ChatGPT/Gemini for generating the tester.py script for HMAC verification and debugging Docker configurations.

🧪 Testing via Curl (Example)

Note: You must calculate the correct X-Signature for this to work, or use the provided tester.py script.

# Run the automated python tester
python tester.py