from abc import ABC, abstractmethod
from typing import Dict, Any

class AutomationProvider(ABC):
    """
    Abstract interface for automation providers.
    This ensures the backend is decoupled from the specific automation implementation (e.g., PyAutoGUI, Selenium, API).
    """

    @abstractmethod
    def validate_job_request(self, data: Dict[str, Any]) -> bool:
        """Validate if the job data is suitable for this provider"""
        pass

    @abstractmethod
    def start_job(self, job_id: str, data: Dict[str, Any]) -> bool:
        """
        Trigger the start of an automation job.
        In a cloud implementation, this might push a message to a queue.
        In a local implementation, this might spawn a thread.
        """
        pass

    @abstractmethod
    def stop_job(self, job_id: str) -> bool:
        """Stop a running job"""
        pass

    @abstractmethod
    def get_provider_status(self) -> Dict[str, Any]:
        """Check health/status of the automation provider"""
        pass
