# Production Background Job System Design

## 1. Architecture Overview

This design uses a **Database-Backed Queue** pattern to ensure reliability and scalability without introducing complex infrastructure (like Redis/RabbitMQ) initially, though it can easily upgrade to them.

### Why this avoids blocking servers?
*   **Decoupling**: The Flask API (`backend/app.py`) **never** executes the automation loop. It only inserts a row into the database.
*   **Asynchronous Processing**: Separate Worker processes (`mock_worker.py` or `local_agent/worker.py`) poll the API/DB for "QUEUED" jobs.
*   **Horizontal Scaling**: You can run 10 workers on 10 different machines. Since they all lock/poll from the central API, they won't conflict (assuming row locking).

## 2. Job Database Schema

We use SQLAlchemy (mapped to SQLite/Postgres).

| Column | Type | Purpose |
| :--- | :--- | :--- |
| `id` | UUID | Unique Job Identifier |
| `status` | ENUM | `created`, `queued`, `running`, `paused`, `completed`, `failed` |
| `total_records` | INT | Total messages to send |
| `processed_count` | INT | Current progress |
| `metadata_json` | JSON | Stores `filepath`, user options, etc. |
| `logs` | JSON | Stores execution history (timestamps) |

## 3. API Endpoints for Lifecycle

1.  **Creation**
    *   `POST /api/jobs` -> Uploads file, creates Job row (Status: `CREATED`). Returns `201 Created`.
2.  **Trigger**
    *   `POST /api/jobs/<id>/start` -> Changes status to `QUEUED`. Worker will now see it.
3.  **Polling (User)**
    *   `GET /api/jobs/<id>` -> Frontend polls this every 2s to show progress bar. Returns generic Job JSON.
4.  **Worker Interaction (Internal)**
    *   `GET /api/internal/poll` -> Worker asks "Is there work?". Returns first `QUEUED` job.
    *   `POST /api/internal/jobs/<id>/progress` -> Worker reports "I sent 1 message". API updates DB.

## 4. Job Execution Flow (Pseudocode)

### Cloud Backend (API)
```python
def start_job(job_id):
    db.update(job_id, status="QUEUED")
    return "OK"
```

### Worker (Desktop Client)
```python
while True:
    # 1. Ask for work
    job = api.get("/internal/poll")
    
    if job:
        # 2. Lock & Load
        api.post(f"/jobs/{job.id}/progress", status="RUNNING")
        data = load_excel(job.filepath)
        
        # 3. Execute Loop
        for row in data:
            if check_pause_signal(): wait()
            
            try:
                whatsapp.send(row.phone, row.msg)
                api.post(f"/jobs/{job.id}/progress", success=+1)
            except Exception:
                api.post(f"/jobs/{job.id}/progress", failure=+1)
                
        # 4. Finish
        api.post(f"/jobs/{job.id}/progress", status="COMPLETED")
    
    sleep(5)
```

## 5. Future Worker Scaling

To support 1000 users:
1.  **Switch DB**: Use PostgreSQL instead of SQLite.
2.  **Row Locking**: In `get_next_queued_job`, use `SELECT * FROM jobs WHERE status='queued' LIMIT 1 FOR UPDATE SKIP LOCKED`. This prevents two workers from grabbing the same job.
3.  **Queue Service**: Replace the database-polling with AWS SQS. The API pushes a message to SQS. Workers listen to SQS.
