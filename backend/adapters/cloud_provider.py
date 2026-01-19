from typing import Dict, Any
from backend.interfaces.automation import AutomationProvider
import logging

logger = logging.getLogger(__name__)

class CloudQueueProvider(AutomationProvider):
    """
    Cloud implementation of the AutomationProvider.
    Instead of running automation locally, this provider would:
    1. Push a message to a Message Queue (SQS, RabbitMQ, Redis).
    2. Wait for a Local Worker to pick it up.
    
    For this prototype, it logs the action.
    """

    def validate_job_request(self, data: Dict[str, Any]) -> bool:
        # Check if user has quota, valid file, etc.
        return True

    def start_job(self, job_id: str, data: Dict[str, Any]) -> bool:
        logger.info(f"[CLOUD] Enqueueing Job {job_id} for processing.")
        # In production: queue_client.send_message(queue_url, json.dumps(data))
        return True

    def stop_job(self, job_id: str) -> bool:
        logger.info(f"[CLOUD] Sending STOP signal for Job {job_id}.")
        # In production: queue_client.send_control_message(job_id, "STOP")
        return True

    def get_provider_status(self) -> Dict[str, Any]:
        return {"status": "online", "mode": "cloud_dispatcher"}
