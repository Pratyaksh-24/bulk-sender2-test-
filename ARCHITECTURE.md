# SaaS Architecture Refactor

This project has been refactored from a monolithic local Flask app into a decoupled SaaS-style architecture.

## 🏗 System Overview

The system is split into two distinct components:
1.  **Cloud Backend**: Stateless, scalable API that manages Users, Jobs, and Files. **(No Automation Logic)**
2.  **Local Agent**: Desktop client that polls for jobs and executes automation. **(Contains PyAutoGUI/WhatsApp Logic)**

### 📂 Folder Structure

```
/
├── backend/                # The Cloud Application
│   ├── api/                # REST API Layer (Routes & Controllers)
│   ├── core/               # Business Logic Layer
│   │   ├── services.py     # Job orchestration
│   │   └── interfaces.py   # Abstract Base Classes (Contracts)
│   ├── models/             # Data Models (Job, Status)
│   ├── adapters/           # Interface Implementations
│   │   └── cloud_provider.py # Queue/Stub implementation for Cloud
│   └── app.py              # Application Entry Point
│
├── local_agent/            # The Local Desktop Worker
│   └── worker.py           # Polling Agent (Runs PyAutoGUI)
│
└── legacy/                 # Old monolithic code (Reference)
```

## 🧩 Layers & Responsibilities

### 1. API Layer (`backend/api`)
-   **Role**: Entry point for the frontend/client.
-   **Responsibility**: Validate requests, handle file uploads, separate HTTP concerns from logic.
-   **Endpoints**:
    -   `POST /jobs`: Upload file & Create Job.
    -   `POST /jobs/{id}/start`: Trigger processing.
    -   `GET /jobs/{id}`: Poll status.

### 2. Service Layer (`backend/core`)
-   **Role**: The "Brain" of the application.
-   **Responsibility**: manages the lifecycle of a Job (Pending -> Processing -> Completed). It does NOT know *how* the job is executed, only that it *needs* to be executed.
-   **Components**:
    -   `JobService`: Manages job state transitions and persistence.

### 3. Interface/Adapter Layer (`backend/interfaces`, `backend/adapters`)
-   **Role**: Dependency Inversion barrier.
-   **Responsibility**: Defines strict contracts for "Automation".
-   **Why?**: This allows the Backend to run in the Cloud without installing `pyautogui` (which requires a display). The `CloudQueueProvider` simply logs/enqueues the request, fulfilling the requirement that the cloud backend does NOT perform automation.

### 4. Local Agent (`local_agent`)
-   **Role**: The Execution Unit.
-   **Responsibility**:
    -   Connects to the Backend.
    -   Downloads the Excel file.
    -   **Executes the WhatsApp Automation** (Logic moved here).
    -   Reports progress back to the API.

## 🚀 How to Run

1.  **Start the Backend**:
    ```bash
    python -m backend.app
    ```
    (Runs on port 8000)

2.  **Start the Local Worker** (Conceptual):
    -   Requires `pyautogui` and desktop session.
    -   Polls the backend for new jobs.

## 🔒 Constraints Met

-   **No WhatsApp Automation in Backend**: The `backend/` folder contains zero calls to `pyautogui` or `webbrowser`.
-   **Pluggable Interface**: `AutomationProvider` allows swapping between a local test runner and a real queue-based cloud dispatcher.
-   **Stateless**: Job state is stored in `JobService` (which references a DB in production). No global variables controlling execution flow.
