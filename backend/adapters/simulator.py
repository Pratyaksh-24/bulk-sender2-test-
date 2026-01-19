import time
import logging
from typing import List, Dict, Any
from backend.interfaces.messaging import MessagingInterface

logger = logging.getLogger(__name__)

class SimulatorAdapter(MessagingInterface):
    """
    Safe Simulator for Cloud Environments.
    Does NOT send real messages.
    Logs delivery attempts and simulates latency.
    """
    
    @property
    def name(self) -> str:
        return "Cloud Simulator (Safe)"

    @property
    def is_cloud_safe(self) -> bool:
        return True

    def send_batch(self, job_id: str, messages: List[Dict[str, Any]]) -> None:
        logger.info(f"[{self.name}] received batch of {len(messages)} for Job {job_id}")
        
        for msg in messages:
            # Simulate Network Latency
            time.sleep(0.1) 
            
            phone = msg.get("phone", "unknown")
            content = msg.get("text", "")[:20]
            
            # Log "Delivery"
            logger.info(f" -> [SIMULATED] Sending to {phone}: '{content}...'")
            
            # Use Callback or DB Update logic here (omitted for brevity)
            # update_message_status(msg_id, "SENT")
