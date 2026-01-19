# SaaS Architecture Reference

## 1. Core Principles

1.  **Stateless Cloud Backend**: The core application (`backend/`) is purely a coordinator. It manages state (Jobs, Users, Logs) but delegates execution to "Adapters".
2.  **Environment Isolation**: 
    *   **Cloud (Vercel/Railway)**: Uses `SimulatorAdapter`. It logs actions but performs NO automation.
    *   **Local (Agent)**: Uses `DesktopAutomationAdapter`. It performs the actual clicks.
3.  **ToS Compliance**: By ensuring the Cloud Backend *physically cannot* execute automation (missing libraries, prohibited by Adapter logic), we avoid running "headless browsers" in a way that violates standard cloud usage policies.

## 2. Pluggable Messaging Engine (`backend/interfaces/messaging.py`)

The system relies on a Protocol:
```python
class MessagingInterface(ABC):
    @property
    def is_cloud_safe(self) -> bool: ...
    def send_batch(self, job_id, messages): ...
```

*   **SimulatorAdapter**: `is_cloud_safe = True`. Returns success immediately (after delay).
*   **DesktopAdapter**: `is_cloud_safe = False`. Uses PyAutoGUI.

## 3. Security & SaaS Features

*   **Authentication**: API Key middleware (`backend/core/auth.py`). Each request MUST have `X-API-KEY`.
*   **Isolation**: Jobs are linked to `user_id`. `JobService` filters queries by the authenticated user.
*   **Quotas**: The `User` model tracks `message_quota`. `JobService.create_job` checks this before allowing creation.
*   **Audit**: Every state change writes to the `audit_logs` table.

## 4. Deployment Strategy

### Phase 1: Cloud Demo (Safe)
1.  Deploy `backend/` to Vercel/Railway.
2.  Set `DEPLOYMENT_MODE=cloud_simulation`.
3.  Users can upload files, "start" jobs, and watch the progress bar move (Simulated).
4.  **Value**: Demonstrates the UI, API, and Billing logic without risk.

### Phase 2: Local Agent (Experimental)
1.  User installs Python Client locally.
2.  User runs `python mock_worker.py --api-key=XYZ`.
3.  The Local Worker polls the Cloud API.
4.  The Worker executes `DesktopAutomationAdapter` on the *local machine*.
5.  **Value**: The "Dangerous" part happens only on the user's hardware, under their control.

## 5. API Reference

*   `POST /api/jobs` (Auth Required)
*   `POST /api/jobs/{id}/start` (Auth Required)
*   `GET /api/jobs` (Returns only YOUR jobs)

## 6. Schema
*   **User**: `id`, `api_key`, `quota`
*   **Job**: `id`, `user_id`, `status`
*   **AuditLog**: `id`, `job_id`, `message`
