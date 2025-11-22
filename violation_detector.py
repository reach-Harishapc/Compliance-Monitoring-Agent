from typing import Dict
from datetime import datetime

class ViolationDetector:
    """Detect and classify compliance violations."""
    
    def __init__(self):
        pass
    
    def detect_violation(self, regulation: str, rule_id: str, description: str, 
                        context: Dict = None) -> Dict:
        """
        Detect and classify a compliance violation.
        
        Args:
            regulation: Regulation violated
            rule_id: Specific rule violated
            description: Violation description
            context: Additional context
        
        Returns:
            Violation details
        """
        # Determine severity based on regulation and rule
        severity = self._determine_severity(regulation, rule_id)
        
        # Generate remediation recommendations
        remediation = self._generate_remediation(regulation, rule_id)
        
        violation = {
            'regulation': regulation,
            'rule_id': rule_id,
            'description': description,
            'severity': severity,
            'detected_at': datetime.now().isoformat(),
            'status': 'Open',
            'remediation': remediation,
            'context': context or {}
        }
        
        return violation
    
    def _determine_severity(self, regulation: str, rule_id: str) -> str:
        """Determine severity level of violation."""
        # Critical violations
        critical_rules = ['AML001', 'AML002', 'AML003', 'PCI001', 'SOX001']
        # High violations
        high_rules = ['KYC001', 'GDPR001', 'SOX002', 'PCI002']
        # Medium violations
        medium_rules = ['KYC002', 'GDPR002', 'SOX003', 'PCI003']
        
        if rule_id in critical_rules:
            return 'Critical'
        elif rule_id in high_rules:
            return 'High'
        elif rule_id in medium_rules:
            return 'Medium'
        else:
            return 'Low'
    
    def _generate_remediation(self, regulation: str, rule_id: str) -> List[str]:
        """Generate remediation steps for violation."""
        remediation_map = {
            'KYC001': [
                'Obtain valid government-issued ID',
                'Verify customer identity through trusted source',
                'Update customer records'
            ],
            'AML001': [
                'File Currency Transaction Report (CTR) with FinCEN',
                'Document transaction purpose and source of funds',
                'Enhanced due diligence if suspicious'
            ],
            'AML002': [
                'File Suspicious Activity Report (SAR)',
                'Investigate transaction pattern',
                'Consider account restrictions'
            ],
            'GDPR001': [
                'Obtain explicit customer consent',
                'Update privacy policy',
                'Document consent records'
            ],
            'SOX001': [
                'Implement audit trail logging',
                'Ensure financial record completeness',
                'Quarterly compliance review'
            ],
            'PCI001': [
                'Enable encryption for card data',
                'Update security protocols',
                'Conduct security audit'
            ]
        }
        
        return remediation_map.get(rule_id, [
            'Review compliance requirements',
            'Implement corrective measures',
            'Document remediation actions'
        ])

# Global violation detector
violation_detector = ViolationDetector()
