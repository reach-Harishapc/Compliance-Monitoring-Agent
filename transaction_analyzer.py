from typing import Dict, List
from datetime import datetime

class TransactionAnalyzer:
    """Analyze transactions for AML compliance."""
    
    def __init__(self):
        # High-risk countries (simplified list)
        self.high_risk_countries = ['North Korea', 'Iran', 'Syria', 'Afghanistan', 'Yemen']
        
        # Suspicious patterns
        self.round_amount_threshold = 1000  # Round amounts like $5000, $10000
    
    def analyze_transaction(self, transaction: Dict, recent_transactions: List[Dict] = None) -> Dict:
        """
        Analyze a transaction for AML red flags.
        
        Args:
            transaction: Transaction details
            recent_transactions: Recent transactions for pattern analysis
        
        Returns:
            Analysis result with risk factors
        """
        risk_factors = []
        risk_score = 0
        
        amount = transaction.get('amount', 0)
        transaction_type = transaction.get('type', 'transfer')
        country = transaction.get('country', 'USA')
        
        # 1. Large cash transaction (CTR requirement - $10K+)
        if transaction_type == 'cash' and amount >= 10000:
            risk_factors.append('Large cash transaction (CTR filing required)')
            risk_score += 30
        
        # 2. High-risk country
        if country in self.high_risk_countries:
            risk_factors.append(f'Transaction to/from high-risk country: {country}')
            risk_score += 40
        
        # 3. Round dollar amounts (potential structuring)
        if amount % self.round_amount_threshold == 0 and amount >= self.round_amount_threshold:
            risk_factors.append(f'Round dollar amount: ${amount:,.0f}')
            risk_score += 15
        
        # 4. Structuring detection (multiple transactions just under $10K)
        if recent_transactions:
            structuring_detected = self._detect_structuring(transaction, recent_transactions)
            if structuring_detected:
                risk_factors.append('Possible structuring: Multiple transactions near $10K threshold')
                risk_score += 50
        
        # 5. Rapid succession transactions
        if recent_transactions and len(recent_transactions) >= 5:
            risk_factors.append(f'High transaction velocity: {len(recent_transactions)} transactions recently')
            risk_score += 20
        
        # Classify risk level
        if risk_score >= 70:
            risk_level = 'Critical'
        elif risk_score >= 50:
            risk_level = 'High'
        elif risk_score >= 30:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'
        
        return {
            'risk_score': min(100, risk_score),
            'risk_level': risk_level,
            'risk_factors': risk_factors,
            'requires_sar': risk_score >= 50,  # Suspicious Activity Report
            'requires_ctr': transaction_type == 'cash' and amount >= 10000  # Currency Transaction Report
        }
    
    def _detect_structuring(self, current_transaction: Dict, recent_transactions: List[Dict]) -> bool:
        """Detect potential structuring (breaking up large transactions to avoid reporting)."""
        amount = current_transaction.get('amount', 0)
        
        # Check if current transaction is just under $10K
        if 8000 <= amount < 10000:
            # Check if there are other similar transactions recently
            similar_transactions = [
                t for t in recent_transactions 
                if 8000 <= t.get('amount', 0) < 10000
            ]
            
            return len(similar_transactions) >= 2
        
        return False
    
    def screen_sanctions_list(self, customer_name: str) -> Dict:
        """
        Screen against sanctions list (simulated).
        
        Args:
            customer_name: Customer name
        
        Returns:
            Screening result
        """
        # Simulated sanctions list
        sanctions_list = ['John Doe', 'Jane Smith', 'Blocked Entity Inc']
        
        is_match = customer_name in sanctions_list
        
        return {
            'customer_name': customer_name,
            'is_sanctioned': is_match,
            'match_type': 'Exact' if is_match else 'None',
            'action_required': 'Block transaction and file SAR' if is_match else 'Proceed'
        }

# Global transaction analyzer
transaction_analyzer = TransactionAnalyzer()
