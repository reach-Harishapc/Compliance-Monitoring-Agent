from typing import Dict, List

class RuleEngine:
    """Compliance rule engine for regulatory validation."""
    
    def __init__(self):
        # Compliance rules by regulation
        self.rules = {
            'KYC': {
                'name': 'Know Your Customer',
                'rules': [
                    {'id': 'KYC001', 'description': 'Customer identity verified', 'threshold': True},
                    {'id': 'KYC002', 'description': 'Address verification completed', 'threshold': True},
                    {'id': 'KYC003', 'description': 'Beneficial ownership disclosed', 'threshold': True}
                ]
            },
            'AML': {
                'name': 'Anti-Money Laundering',
                'rules': [
                    {'id': 'AML001', 'description': 'Cash transaction over $10,000', 'threshold': 10000},
                    {'id': 'AML002', 'description': 'Structuring detection (multiple transactions)', 'threshold': 10000},
                    {'id': 'AML003', 'description': 'High-risk country transaction', 'threshold': True},
                    {'id': 'AML004', 'description': 'Unusual transaction patterns', 'threshold': True}
                ]
            },
            'GDPR': {
                'name': 'General Data Protection Regulation',
                'rules': [
                    {'id': 'GDPR001', 'description': 'Customer consent obtained', 'threshold': True},
                    {'id': 'GDPR002', 'description': 'Data retention period compliant', 'threshold': 365},
                    {'id': 'GDPR003', 'description': 'Right to be forgotten supported', 'threshold': True}
                ]
            },
            'SOX': {
                'name': 'Sarbanes-Oxley Act',
                'rules': [
                    {'id': 'SOX001', 'description': 'Financial records auditable', 'threshold': True},
                    {'id': 'SOX002', 'description': 'Internal controls documented', 'threshold': True},
                    {'id': 'SOX003', 'description': 'Segregation of duties maintained', 'threshold': True}
                ]
            },
            'PCI_DSS': {
                'name': 'Payment Card Industry Data Security Standard',
                'rules': [
                    {'id': 'PCI001', 'description': 'Card data encrypted', 'threshold': True},
                    {'id': 'PCI002', 'description': 'Access controls implemented', 'threshold': True},
                    {'id': 'PCI003', 'description': 'Security monitoring active', 'threshold': True}
                ]
            }
        }
    
    def validate_compliance(self, regulation: str, data: Dict) -> Dict:
        """
        Validate compliance against specific regulation.
        
        Args:
            regulation: Regulation code (KYC, AML, GDPR, SOX, PCI_DSS)
            data: Data to validate
        
        Returns:
            Validation result
        """
        if regulation not in self.rules:
            return {'valid': False, 'error': f'Unknown regulation: {regulation}'}
        
        regulation_info = self.rules[regulation]
        rules = regulation_info['rules']
        
        passed = []
        failed = []
        
        for rule in rules:
            rule_id = rule['id']
            check_result = data.get(rule_id, False)
            
            if check_result:
                passed.append(rule)
            else:
                failed.append(rule)
        
        compliance_score = (len(passed) / len(rules)) * 100 if rules else 0
        
        return {
            'regulation': regulation_info['name'],
            'compliance_score': round(compliance_score, 1),
            'passed_rules': passed,
            'failed_rules': failed,
            'is_compliant': len(failed) == 0
        }
    
    def calculate_overall_score(self, compliance_results: List[Dict]) -> float:
        """Calculate overall compliance score across all regulations."""
        if not compliance_results:
            return 0.0
        
        total_score = sum(result.get('compliance_score', 0) for result in compliance_results)
        return round(total_score / len(compliance_results), 1)

# Global rule engine
rule_engine = RuleEngine()
