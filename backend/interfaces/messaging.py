from abc import ABC, abstractmethod
from typing import Dict, Any, List

class MessagingInterface(ABC):
    """
    Abstract Protocol for Messaging Adapters.
    This ensures the 'How' is completely decoupled from the 'What'.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Friendly name of the adapter"""
        pass
        
    @property
    @abstractmethod
    def is_cloud_safe(self) -> bool:
        """
        Flag to indicate if this adapter is safe to run in a stateless cloud environment.
        Desktop Automation Adapters MUST return False.
        Simulator Adapters SHOULD return True.
        """
        pass

    @abstractmethod
    def send_batch(self, job_id: str, messages: List[Dict[str, Any]]) -> None:
        """
        Process a batch of messages. 
        Note: In a real async system, this might just enqueue them.
        """
        pass
