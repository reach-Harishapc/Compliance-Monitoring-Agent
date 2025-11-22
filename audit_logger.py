from typing import Dict
from datetime import datetime

class AuditLogger:
    """Comprehensive audit logging for compliance."""
    
    def __init__(self):
        self.event_types = [
            'Transaction Reviewed',
            'Violation Detected',
            'Report Generated',
            'Rule Changed',
            'Customer Screened',
            'Compliance Check'
        ]
    
    def log_event(self, event_type: str, description: str, user: str = 'System',
                  details: Dict = None) -> Dict:
        """
        Log an audit event.
        
        Args:
            event_type: Type of event
            description: Event description
            user: User who triggered event
            details: Additional details
        
        Returns:
            Audit log entry
        """
        log_entry = {
            'event_type': event_type,
            'description': description,
            'user': user,
            'timestamp': datetime.now().isoformat(),
            'details': details or {},
            'log_id': self._generate_log_id()
        }
        
        return log_entry
    
    def _generate_log_id(self) -> str:
        """Generate unique log ID."""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S%f')
        return f"LOG-{timestamp}"

# Global audit logger
audit_logger = AuditLogger()
